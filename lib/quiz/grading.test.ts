import { describe, expect, it } from "vitest";
import { readFileSync, readdirSync } from "node:fs";
import { Question } from "@/content/questionSchema";
import { PublicQuestion } from "@/content/quizPublicSchema";
import { grade, publicQuestion } from "./grading";
import { validateQuizReferences } from "@/content/quizValidation";
import { Region } from "@/content/schema";
import { eligibleCredits } from "./progression";

const bank = readdirSync("content/questions").filter(file => file.endsWith(".json")).map(file => Question.parse(JSON.parse(readFileSync(`content/questions/${file}`, "utf8"))));

describe("campaign quiz content and grading boundary", () => {
  it("has five questions per campaign grounded in the final scenes and citations", () => {
    expect(bank).toHaveLength(60);
    const regions = ["aegyptus", "africa_prov", "asia", "britannia", "dacia", "gallia", "germania", "graecia", "hispania", "italia", "judaea", "syria"].map(id => Region.parse(JSON.parse(readFileSync(`content/regions/${id}.json`, "utf8"))));
    expect(validateQuizReferences(bank, regions)).toEqual([]);
    expect(validateQuizReferences(bank.slice(1), regions)).toContain("aegyptus: a quiz requires exactly five questions");
  });
  it("allowlists public fields instead of subtracting a single key", () => {
    for (const question of bank) {
      const result = publicQuestion(question);
      expect(Object.keys(result).sort()).toEqual(["id", "options", "prompt"]);
      expect(PublicQuestion.safeParse(result).success).toBe(true);
      expect(JSON.stringify(result)).not.toContain(question.explanation);
      expect(JSON.stringify(result)).not.toContain("feedbackByOptionId");
    }
  });
  it("grades every option and returns feedback for the selected ID, including correct answers", () => {
    for (const question of bank) for (const option of question.options) {
      const result = grade(question, option.id);
      expect(result.correct).toBe(option.id === question.correctOptionId);
      expect(result.feedback).toBe(question.feedbackByOptionId[option.id]);
      expect(result.feedback.split(/\s+/).length).toBeLessThan(30);
    }
  });
  it("rejects mismatched options and malformed or incomplete feedback", () => {
    expect(() => grade(bank[0], "foreign-option")).toThrow("does not belong");
    expect(Question.safeParse({ ...bank[0], feedbackByOptionId: { ...bank[0].feedbackByOptionId, z: "Unknown" } }).success).toBe(false);
    expect(Question.safeParse({ ...bank[0], feedbackByOptionId: { a: "Only one" } }).success).toBe(false);
    expect(Question.safeParse({ ...bank[0], options: [bank[0].options[0], ...bank[0].options.slice(0, 3)] }).success).toBe(false);
  });
  it("keeps campaign credits distinct and leaves disputed details out of the Italia answer key", () => {
    const italia = bank.filter(question => question.regionId === "italia");
    const galliaIds = new Set(bank.filter(question => question.regionId === "gallia").map(question => question.id));
    expect(eligibleCredits(italia.map(question => ({ questionId: question.id, difficulty: question.difficulty })), galliaIds).reduce((sum, credit) => sum + credit.xp, 0)).toBe(80);
    for (const question of italia) {
      expect(() => grade(question, bank[0].correctOptionId)).toThrow("does not belong");
      const correct = question.options.find(option => option.id === question.correctOptionId)!;
      expect(correct.text).not.toMatch(/10 January|11 January|Fiumicino|Pisciatello|eyewitness transcript/i);
    }
    expect(italia[0].prompt).toContain("In Caesar's account");
  });
  it("keeps disputed Britannia numbers, dates and the manner of death out of the answer key", () => {
    const britannia = bank.filter(question => question.regionId === "britannia");
    expect(eligibleCredits(britannia.map(question => ({ questionId: question.id, difficulty: question.difficulty })), new Set()).reduce((sum, credit) => sum + credit.xp, 0)).toBe(90);
    for (const question of britannia) {
      const correct = question.options.find(option => option.id === question.correctOptionId)!;
      expect(`${question.prompt} ${correct.text}`).not.toMatch(/\d|poison|sickness|thousand/i);
    }
  });
  it("treats the capture of Decebalus as a claim and leaves the doubtful treasure out of the Dacia answers", () => {
    const dacia = bank.filter(question => question.regionId === "dacia");
    expect(eligibleCredits(dacia.map(question => ({ questionId: question.id, difficulty: question.difficulty })), new Set()).reduce((sum, credit) => sum + credit.xp, 0)).toBe(90);
    for (const question of dacia) expect(question.options.find(option => option.id === question.correctOptionId)!.text).not.toMatch(/gold|treasure|captured/i);
  });
  it("keeps the unknown fate of Critolaus out of the Graecia answers", () => {
    const graecia = bank.filter(question => question.regionId === "graecia");
    expect(eligibleCredits(graecia.map(question => ({ questionId: question.id, difficulty: question.difficulty })), new Set()).reduce((sum, credit) => sum + credit.xp, 0)).toBe(80);
    for (const question of graecia) expect(question.options.find(option => option.id === question.correctOptionId)!.text).not.toMatch(/Critolaus|drowned|poison/i);
  });
  it("keeps the worst of Numantia's hunger out of the Hispania quiz", () => {
    const hispania = bank.filter(question => question.regionId === "hispania");
    expect(hispania.map(question => question.beatIds[0])).not.toContain("fifty-for-the-parade");
    expect(eligibleCredits(hispania.map(question => ({ questionId: question.id, difficulty: question.difficulty })), new Set()).reduce((sum, credit) => sum + credit.xp, 0)).toBe(90);
  });
  it("asks nothing about the deaths at Masada", () => {
    const judaea = bank.filter(question => question.regionId === "judaea");
    expect(judaea.map(question => question.beatIds[0])).not.toContain("ten-lots");
    expect(eligibleCredits(judaea.map(question => ({ questionId: question.id, difficulty: question.difficulty })), new Set()).reduce((sum, credit) => sum + credit.xp, 0)).toBe(90);
  });
  it("asks for the disagreement about Zenobia's end and not for one version of it", () => {
    const syria = bank.filter(question => question.regionId === "syria");
    const ending = syria.find(question => question.beatIds[0] === "two-endings-for-a-queen");
    expect(ending?.options.find(option => option.id === ending.correctOptionId)?.text).toBe("They disagree with one another");
    expect(eligibleCredits(syria.map(question => ({ questionId: question.id, difficulty: question.difficulty })), new Set()).reduce((sum, credit) => sum + credit.xp, 0)).toBe(90);
  });
  it("never claims a verdict for the trial of Apuleius", () => {
    const africa = bank.filter(question => question.regionId === "africa_prov");
    expect(JSON.stringify(africa.map(question => ({ ...question, sources: [] })))).not.toMatch(/acquit|verdict|found guilty/i);
    expect(eligibleCredits(africa.map(question => ({ questionId: question.id, difficulty: question.difficulty })), new Set()).reduce((sum, credit) => sum + credit.xp, 0)).toBe(90);
  });
  it("separates what Acts says about Ephesus from what an inscription shows", () => {
    const asia = bank.filter(question => question.regionId === "asia");
    expect(asia.find(question => question.beatIds[0] === "everybody-goes-home")?.explanation).toContain("Only Acts describes the riot");
    expect(eligibleCredits(asia.map(question => ({ questionId: question.id, difficulty: question.difficulty })), new Set()).reduce((sum, credit) => sum + credit.xp, 0)).toBe(90);
  });
  it("asks nothing about how Varus died", () => {
    const germania = bank.filter(question => question.regionId === "germania");
    expect(germania.map(question => question.beatIds[0])).not.toContain("the-fourth-day");
    expect(eligibleCredits(germania.map(question => ({ questionId: question.id, difficulty: question.difficulty })), new Set()).reduce((sum, credit) => sum + credit.xp, 0)).toBe(90);
  });
  it("lets the Aegyptus quiz reward doubt about Cleopatra's death instead of naming a cause", () => {
    const aegyptus = bank.filter(question => question.regionId === "aegyptus");
    expect(eligibleCredits(aegyptus.map(question => ({ questionId: question.id, difficulty: question.difficulty })), new Set()).reduce((sum, credit) => sum + credit.xp, 0)).toBe(90);
    const death = aegyptus.find(question => question.beatIds.includes("the-truth-no-one-knows"))!;
    expect(death.options.find(option => option.id === death.correctOptionId)!.text).toBe("That no one knows the truth of it");
  });
});
