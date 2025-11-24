import { apiBase } from "./client";

export type QuestionPayload = {
  prompt: string;
  follow_ups?: string[];
};

export type TrialCreateRequest = {
  defendant_model: string;
  juror_models: string[];
  judge_model: string;
  round_count: number;
  questions: QuestionPayload[];
};

export async function createTrial(payload: TrialCreateRequest) {
  const res = await fetch(`${apiBase}/trials`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: localStorage.getItem("token") ?? "",
    },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`Failed to create trial: ${detail}`);
  }
  return res.json();
}
