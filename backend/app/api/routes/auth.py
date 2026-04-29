"""Authentication routes."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.config.database import get_db
from app.exceptions import GitHubIntegrationError
from app.models.user import User
from app.schemas.auth import (
    GitHubAuthRequest,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
)
from app.schemas.user import UserOut
from app.services.auth_service import AuthService
from app.services.github_service import GitHubService
from app.services.user_service import UserService
from app.utils.encryption import encrypt_value
from app.utils.security import create_access_token, create_refresh_token

router = APIRouter()


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    service = UserService(db)
    user = await service.register_user(payload.email, payload.password, payload.full_name)
    access = create_access_token(user.id, extra_claims={"email": user.email, "role": user.role.value})
    refresh = create_refresh_token(user.id)
    return TokenResponse(
        access_token=access,
        refresh_token=refresh,
        expires_in=AuthService.access_token_expires_in_seconds(),
    )


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    service = AuthService(db)
    _, access, refresh = await service.authenticate(payload.email, payload.password)
    return TokenResponse(
        access_token=access,
        refresh_token=refresh,
        expires_in=AuthService.access_token_expires_in_seconds(),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh(payload: RefreshRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    service = AuthService(db)
    access, new_refresh = await service.refresh(payload.refresh_token)
    return TokenResponse(
        access_token=access,
        refresh_token=new_refresh,
        expires_in=AuthService.access_token_expires_in_seconds(),
    )


@router.get("/me", response_model=UserOut)
async def me(current: User = Depends(get_current_user)) -> User:
    return current


@router.post("/github", response_model=TokenResponse)
async def github_login(
    payload: GitHubAuthRequest, db: AsyncSession = Depends(get_db)
) -> TokenResponse:
    github = GitHubService()
    access_token = await github.exchange_oauth_code(payload.code)
    profile = await GitHubService(token=access_token).get_authenticated_user()

    email = profile.get("email")
    login_name = profile.get("login")
    if not email:
        raise GitHubIntegrationError("GitHub profile did not include an email")
    full_name = profile.get("name") or login_name or email

    user_service = UserService(db)
    user = await user_service.get_by_email(email)
    if not user:
        from app.schemas.user import UserCreate

        user = await user_service.create_user(
            UserCreate(
                email=email,
                full_name=full_name,
                github_username=login_name,
                avatar_url=profile.get("avatar_url"),
                password=None,
            )
        )

    user.github_username = login_name
    user.github_token = encrypt_value(access_token)
    user.avatar_url = profile.get("avatar_url") or user.avatar_url
    await db.commit()

    access = create_access_token(
        user.id, extra_claims={"email": user.email, "role": user.role.value}
    )
    refresh_token = create_refresh_token(user.id)
    return TokenResponse(
        access_token=access,
        refresh_token=refresh_token,
        expires_in=AuthService.access_token_expires_in_seconds(),
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(_: User = Depends(get_current_user)) -> None:
    """Stateless JWT logout — clients drop their tokens. Returns 204."""
    return None
