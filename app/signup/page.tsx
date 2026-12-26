import { AuthPage } from "@/app/_components/shell/AuthPage";
import { privateMetadata } from "@/lib/site";

export const metadata = privateMetadata("Sign up — Imperium");

export default function SignupPage() {
  return <AuthPage mode="signup" />;
}
