import { useState } from "react";
import { useSearchParams } from "react-router-dom";
import { authApi } from "../api/authApi";
import { normalizeApiError } from "../api/error";
import { useAuth } from "../hooks/useAuth";
export default function VerifyEmail(){const [params]=useSearchParams();const {refreshUser}=useAuth();const [message,setMessage]=useState("");const [error,setError]=useState("");const [loading,setLoading]=useState(false);async function verify(){const uid=params.get("uid"),token=params.get("token");if(!uid||!token){setError("Invalid verification link.");return;}setLoading(true);try{setMessage((await authApi.confirmEmailVerification({uid,token})).message);await refreshUser();}catch(err){setError(normalizeApiError(err).message);}finally{setLoading(false);}}return <section className="form-card auth-card"><h1>Email verification</h1>{message&&<div className="success-message">{message}</div>}{error&&<div className="error-message">{error}</div>}<button onClick={()=>void verify()} disabled={loading}>{loading?"Verifying…":"Verify email"}</button></section>}
