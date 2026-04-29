import { useEffect, useMemo } from "react";

import { Avatar } from "@/components/common/Avatar";
import { Badge } from "@/components/common/Badge";
import { Card } from "@/components/common/Card";
import { LoadingSpinner } from "@/components/common/LoadingSpinner";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { fetchTasksThunk, updateTaskStatusThunk } from "@/store/slices/taskSlice";
import { showToast } from "@/store/slices/uiSlice";
import { TASK_STATUS_LABEL } from "@/utils/constants";
import { formatDate } from "@/utils/formatters";
import { cn } from "@/utils/helpers";
import type { Task, TaskStatus } from "@/types";

const COLUMNS: TaskStatus[] = ["TO_DO", "IN_PROGRESS", "DONE", "BLOCKED"];

export function TaskBoardPage() {
  const dispatch = useAppDispatch();
  const projectId = useAppSelector((state) => state.project.selectedId);
  const { items, status, error } = useAppSelector((state) => state.task);

  useEffect(() => {
    if (!projectId) return;
    dispatch(fetchTasksThunk({ projectId }));
  }, [dispatch, projectId]);

  const grouped = useMemo(() => {
    const map = new Map<TaskStatus, Task[]>(COLUMNS.map((c) => [c, []]));
    for (const task of items) {
      const list = map.get(task.status) ?? [];
      list.push(task);
      map.set(task.status, list);
    }
    return map;
  }, [items]);

  if (!projectId) {
    return (
      <Card title="No project selected">
        <p className="text-sm text-ws-dark-600">
          Pick a project from the header dropdown to manage its tasks.
        </p>
      </Card>
    );
  }

  if (status === "loading" && items.length === 0) {
    return (
      <div className="flex h-64 items-center justify-center">
        <LoadingSpinner label="Loading tasks" />
      </div>
    );
  }

  const handleAdvance = async (task: Task) => {
    const next: Record<TaskStatus, TaskStatus> = {
      TO_DO: "IN_PROGRESS",
      IN_PROGRESS: "DONE",
      DONE: "DONE",
      BLOCKED: "IN_PROGRESS",
    };
    if (next[task.status] === task.status) return;
    try {
      await dispatch(
        updateTaskStatusThunk({ id: task.id, status: next[task.status] }),
      ).unwrap();
      dispatch(
        showToast({
          title: "Task updated",
          description: `${task.title} → ${TASK_STATUS_LABEL[next[task.status]]}`,
          variant: "success",
        }),
      );
    } catch (err) {
      dispatch(
        showToast({
          title: "Update failed",
          description: err instanceof Error ? err.message : "Unknown error",
          variant: "danger",
        }),
      );
    }
  };

  return (
    <div className="flex flex-col gap-4">
      <header>
        <h1 className="text-2xl">Task Board</h1>
        <p className="text-sm text-ws-dark-600">
          Click a card to advance its status — DONE auto-stamps the completion date.
        </p>
        {error && <p className="mt-2 text-sm text-ws-danger-500">{error}</p>}
      </header>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {COLUMNS.map((column) => {
          const tasks = grouped.get(column) ?? [];
          return (
            <div
              key={column}
              className="flex flex-col gap-3 rounded-lg border border-ws-dark-300 bg-ws-dark-100 p-3"
            >
              <header className="flex items-center justify-between px-1">
                <h3 className="text-sm font-semibold uppercase tracking-wide text-ws-dark-700">
                  {TASK_STATUS_LABEL[column]}
                </h3>
                <Badge variant="neutral">{tasks.length}</Badge>
              </header>
              <ul className="flex flex-col gap-2">
                {tasks.map((task) => (
                  <li
                    key={task.id}
                    className={cn(
                      "rounded-md border border-ws-dark-300 bg-ws-dark-50 p-3 transition-shadow hover:shadow-md cursor-pointer",
                    )}
                    onClick={() => handleAdvance(task)}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <p className="font-semibold text-ws-dark-800 text-sm">
                        {task.title}
                      </p>
                      <Badge
                        variant={
                          task.priority === "HIGH"
                            ? "danger"
                            : task.priority === "LOW"
                              ? "info"
                              : "warning"
                        }
                      >
                        {task.priority}
                      </Badge>
                    </div>
                    {task.description && (
                      <p className="mt-1 text-xs text-ws-dark-600 line-clamp-2">
                        {task.description}
                      </p>
                    )}
                    <div className="mt-3 flex items-center justify-between text-xs text-ws-dark-600">
                      <span>Due {formatDate(task.due_date)}</span>
                      {task.assigned_to && (
                        <Avatar
                          name={task.assigned_to.slice(0, 8)}
                          size={22}
                        />
                      )}
                    </div>
                  </li>
                ))}
                {tasks.length === 0 && (
                  <li className="rounded-md border border-dashed border-ws-dark-300 px-3 py-6 text-center text-xs text-ws-dark-600">
                    No tasks
                  </li>
                )}
              </ul>
            </div>
          );
        })}
      </div>
    </div>
  );
}
