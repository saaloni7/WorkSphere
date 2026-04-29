import { format, parseISO } from "date-fns";
import { GitBranch, GitCommit, GitMerge, GitPullRequest } from "lucide-react";

import { Avatar } from "@/components/common/Avatar";
import { BarChartCard } from "@/components/charts/BarChartCard";
import { Card } from "@/components/common/Card";
import { LineChartCard } from "@/components/charts/LineChartCard";
import { chartPalette } from "@/styles/theme";
import type {
  CommitsTimePoint,
  GitActivitySummary,
  TopContributor,
} from "@/types";

interface Props {
  activity: GitActivitySummary;
  commitsOverTime: CommitsTimePoint[];
  topContributors: TopContributor[];
}

export function GitActivityPanel({
  activity,
  commitsOverTime,
  topContributors,
}: Props) {
  const lineData = commitsOverTime.map((p) => ({
    date: safeDate(p.date),
    commits: p.commits,
  }));

  const barData = topContributors.map((c) => ({
    name: c.full_name,
    commits: c.commits,
  }));

  return (
    <Card title="Git Activity" subtitle="Live view, refreshes every 5 minutes">
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <Stat label="Commits" value={activity.commits} change="+23%" icon={<GitCommit size={16} />} tone="primary" />
        <Stat label="PRs" value={activity.prs} change="+14%" icon={<GitPullRequest size={16} />} tone="info" />
        <Stat label="Merged" value={activity.merged} change="+20%" icon={<GitMerge size={16} />} tone="success" />
        <Stat label="Branches" value={activity.branches} change="+7%" icon={<GitBranch size={16} />} tone="warning" />
      </div>

      <div className="mt-5 grid grid-cols-1 gap-4 lg:grid-cols-2">
        <div>
          <h4 className="mb-2 text-sm font-semibold text-ws-dark-700">
            Commits over time
          </h4>
          <LineChartCard
            data={lineData}
            xKey="date"
            series={[
              { dataKey: "commits", name: "Commits", color: chartPalette.actual },
            ]}
            height={180}
          />
        </div>
        <div>
          <h4 className="mb-2 text-sm font-semibold text-ws-dark-700">
            Top contributors
          </h4>
          {barData.length > 0 ? (
            <BarChartCard
              data={barData}
              xKey="name"
              yKey="commits"
              layout="vertical"
              height={180}
              colors={[
                "#4F7CFF",
                "#22C55E",
                "#A855F7",
                "#F59E0B",
                "#22D3EE",
              ]}
              showValueLabels
            />
          ) : (
            <p className="py-12 text-center text-xs text-ws-dark-600">
              No contributor data yet.
            </p>
          )}
          {topContributors.length > 0 && (
            <ul className="mt-3 space-y-2">
              {topContributors.slice(0, 5).map((c) => (
                <li
                  key={c.user_id}
                  className="flex items-center gap-2 text-xs text-ws-dark-700"
                >
                  <Avatar name={c.full_name} src={c.avatar_url} size={24} />
                  <span className="flex-1 text-truncate">{c.full_name}</span>
                  <span className="font-semibold text-ws-dark-800">
                    {c.commits} commits
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </Card>
  );
}

function safeDate(value: string) {
  try {
    return format(parseISO(value), "MMM d");
  } catch {
    return value;
  }
}

function Stat({
  label,
  value,
  change,
  icon,
  tone,
}: {
  label: string;
  value: number;
  change: string;
  icon: React.ReactNode;
  tone: "primary" | "info" | "success" | "warning";
}) {
  const toneClass = {
    primary: "text-ws-primary-400",
    info: "text-ws-info-400",
    success: "text-ws-success-500",
    warning: "text-ws-warning-600",
  }[tone];
  return (
    <div className="rounded-md border border-ws-dark-300 bg-ws-dark-50 p-3">
      <div className={`flex items-center gap-2 text-xs ${toneClass}`}>
        {icon}
        <span>{label}</span>
      </div>
      <p className="mt-1 font-heading text-xl font-bold text-ws-dark-800">
        {value}
      </p>
      <p className="text-xs text-ws-success-500">{change}</p>
    </div>
  );
}
