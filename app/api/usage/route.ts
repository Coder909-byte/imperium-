import { QuizError } from "@/lib/quiz/grading";
import { quizRoute, requestJSON } from "@/lib/quiz/http";
import { UsageInput } from "@/lib/usage/contracts";
import { isKnown, recordUsage } from "@/lib/usage/record";

export async function POST(request: Request) {
  return quizRoute(async () => {
    const input = UsageInput.parse(await requestJSON(request));
    if (!isKnown(input)) throw new QuizError(400, "This event does not name a published story.");
    await recordUsage(input);
    return new Response(null, { status: 204, headers: { "Cache-Control": "no-store" } });
  });
}
