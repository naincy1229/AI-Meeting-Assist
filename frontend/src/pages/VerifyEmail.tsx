import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { CheckCircle2, XCircle, Loader2, Sparkles } from "lucide-react";
import { authService } from "@/services/authService";

export default function VerifyEmail() {
  const [params] = useSearchParams();
  const [status, setStatus] = useState<"loading" | "success" | "error">("loading");

  useEffect(() => {
    const token = params.get("token");
    if (!token) {
      setStatus("error");
      return;
    }
    authService.verifyEmail(token).then(() => setStatus("success")).catch(() => setStatus("error"));
  }, [params]);

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-gray-950 px-4 text-center">
      <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-xl bg-brand-600">
        <Sparkles className="h-6 w-6 text-white" />
      </div>
      {status === "loading" && <Loader2 className="mt-6 h-10 w-10 animate-spin text-brand-500" />}
      {status === "success" && (
        <>
          <CheckCircle2 className="mt-6 h-10 w-10 text-emerald-400" />
          <h1 className="mt-4 text-xl font-bold text-white">Email verified!</h1>
          <p className="mt-1 text-sm text-gray-500">Your account is now fully active.</p>
          <Link to="/login" className="btn-primary mt-6">Log in</Link>
        </>
      )}
      {status === "error" && (
        <>
          <XCircle className="mt-6 h-10 w-10 text-red-400" />
          <h1 className="mt-4 text-xl font-bold text-white">Verification failed</h1>
          <p className="mt-1 text-sm text-gray-500">This link may be invalid or expired.</p>
          <Link to="/login" className="btn-secondary mt-6">Back to login</Link>
        </>
      )}
    </div>
  );
}
