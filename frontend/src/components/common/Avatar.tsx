import { useState } from "react";

import { cn } from "@/utils/helpers";
import { initialsOf } from "@/utils/formatters";

interface AvatarProps {
  name: string;
  src?: string | null;
  size?: number;
  className?: string;
}

const palette = [
  "from-ws-primary-400 to-ws-primary-600",
  "from-ws-info-400 to-ws-info-600",
  "from-ws-success-500 to-ws-success-700",
  "from-ws-warning-500 to-ws-warning-700",
  "from-ws-danger-400 to-ws-danger-600",
  "from-ws-purple-400 to-ws-purple-600",
];

function colorFor(name: string) {
  let hash = 0;
  for (let i = 0; i < name.length; i++) hash = (hash * 31 + name.charCodeAt(i)) | 0;
  return palette[Math.abs(hash) % palette.length];
}

export function Avatar({ name, src, size = 40, className }: AvatarProps) {
  const [errored, setErrored] = useState(false);
  const showImage = src && !errored;
  return (
    <div
      className={cn(
        "relative inline-flex select-none items-center justify-center overflow-hidden rounded-full bg-gradient-to-br text-white font-semibold",
        !showImage && colorFor(name),
        className,
      )}
      style={{ width: size, height: size, fontSize: size * 0.4 }}
      aria-label={name}
    >
      {showImage ? (
        <img
          src={src ?? undefined}
          alt={name}
          className="h-full w-full object-cover"
          onError={() => setErrored(true)}
        />
      ) : (
        <span>{initialsOf(name)}</span>
      )}
    </div>
  );
}
