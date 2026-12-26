import { z } from "zod";
import { QuizId } from "@/content/quizPublicSchema";

export const ProblemKind = z.enum(["scene_artwork", "narration", "ambience", "page"]);
const visit = { visitId: z.uuid() };

export const UsageInput = z.discriminatedUnion("name", [
  z.object({ ...visit, name: z.literal("beat_viewed"), regionId: QuizId, beatId: QuizId }).strict(),
  z.object({ ...visit, name: z.literal("quiz_started"), regionId: QuizId }).strict(),
  z.object({ ...visit, name: z.literal("quiz_finished"), regionId: QuizId }).strict(),
  z.object({ ...visit, name: z.literal("problem"), kind: ProblemKind, regionId: QuizId.optional(), detail: z.string().max(200).optional() }).strict(),
]);
export type UsageInput = z.infer<typeof UsageInput>;
