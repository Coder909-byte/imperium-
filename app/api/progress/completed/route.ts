import { completedRegions } from "@/lib/quiz/regionProgress";
import { jsonResponse, quizContext, quizRoute } from "@/lib/quiz/http";

export async function GET(request: Request) {
  return quizRoute(async () => {
    const { owner } = await quizContext(request);
    return jsonResponse({ completed: owner.userId ? await completedRegions(owner.userId) : [] });
  });
}
