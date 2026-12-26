import { AuthPage } from "@/app/_components/shell/AuthPage";
import { privateMetadata } from "@/lib/site";

export const metadata = privateMetadata("Log in — Imperium");

export default function LoginPage() {
  return <AuthPage mode="login" />;
}
