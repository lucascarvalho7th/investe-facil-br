import { persisted } from "./storage.svelte";

/** Journey checklist: stepId -> list of checked item indexes. */
export const journey = persisted<Record<string, number[]>>("journey", {});

/** Quiz answers: questionId -> option index. */
export const quiz = persisted<Record<string, number>>("quiz", {});
