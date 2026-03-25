export type SummaryStats = {
  processed_calls: number;
  queued_calls: number;
  average_score: number;
  manual_review_percent: number;
};

export type CallItem = {
  id: string;
  date: string;
  manager: string;
  duration: number;
  status: string;
  status_label: string;
  overall_score: number | null;
  needs_manual_review: boolean;
  tags: string[];
};

export type TrendPoint = {
  period: string;
  average_score: number;
  calls_count: number;
};
