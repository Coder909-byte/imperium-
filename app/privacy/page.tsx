import { Shell } from "@/app/_components/shell/Shell";
import { publicMetadata } from "@/lib/site";

export const metadata = publicMetadata({
  title: "Privacy — Imperium",
  description: "What Imperium stores in your browser and on its server, and how to avoid it.",
  path: "/privacy",
});

const SECTIONS = [
  { title: "Without an account", body: "Your browser stores the parts of each story you have seen, where you stopped, your sound settings and references to finished quizzes. Starting a quiz sets a cookie so that its answers belong to you, and the server keeps those answers. Clearing this site's data removes the browser copy." },
  { title: "With an account", body: "The server stores your name, email address, a scrambled form of your password if you set one, your progress, quiz answers, XP and streak. It also keeps the network address and browser type of each sign-in session. Signing in with Google shares your name, email address and picture with Imperium." },
  { title: "What gets counted", body: "Imperium counts which parts of a story are opened, whether a quiz is started or finished, and faults such as artwork that failed to load. Each count carries a random number that lasts until you close the tab. It is not linked to your account, and no advertising or outside analytics service is involved." },
  { title: "Opting out of counting", body: "Turn on Global Privacy Control or Do Not Track in your browser. Imperium then sends no counts or fault reports. Everything else works the same." },
];

export default function PrivacyPage() {
  return (
    <Shell account>
      <main id="main-content" className="shell-width py-12" style={{ maxWidth: "46rem" }}>
        <h1 className="shell-heading">Privacy</h1>
        {SECTIONS.map(section => (
          <section key={section.title} className="mt-9">
            <h2 className="text-2xl">{section.title}</h2>
            <p className="mt-3 leading-relaxed">{section.body}</p>
          </section>
        ))}
      </main>
    </Shell>
  );
}
