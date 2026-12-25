import { useState, useEffect } from "react";
import { apiFetch } from "../apiClient";

export default function Team() {
  const [team, setTeam] = useState(null);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);

  const fetchTeam = async () => {
    const res = await apiFetch("/api/team");
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      throw new Error(data.detail || "Jamoa ma'lumotlarini yuklab bo'lmadi");
    }
    return res.json();
  };

  useEffect(() => {
    let active = true;
    const load = () =>
      fetchTeam()
        .then((t) => {
          if (active) setTeam(t);
        })
        .catch((e) => {
          if (active) setErr(e.message);
        });
    load();
    const interval = setInterval(load, 10000);
    return () => {
      active = false;
      clearInterval(interval);
    };
  }, []);

  async function send(path, e) {
    e?.preventDefault();
    const form = e?.currentTarget;
    setBusy(true);
    setErr("");
    try {
      const body = form ? JSON.stringify(Object.fromEntries(new FormData(form))) : undefined;
      const res = await apiFetch("/api/team" + path, {
        method: "POST",
        headers: body ? { "Content-Type": "application/json" } : undefined,
        body,
      });
      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail || "Amalni bajarib bo'lmadi");
      }
      form?.reset();
      setTeam(await fetchTeam());
    } catch (x) {
      setErr(x.message);
    } finally {
      setBusy(false);
    }
  }

  const input =
    "rounded-lg px-3 py-3 min-h-[44px] bg-black/60 border border-white/20 w-full text-white";
  const button =
    "px-4 py-3 min-h-[44px] rounded-lg font-bold text-black bg-amber-400 hover:bg-amber-300 disabled:opacity-50";

  return (
    <section className="bg-stone-900 rounded-2xl p-6 max-w-3xl mx-auto grid gap-5">
      <h2 className="text-2xl font-black">
        {team?.name || "Jamoam"} {team?.city ? `· ${team.city}` : ""}
      </h2>
      {err && (
        <p role="alert" className="text-red-300">
          {err}
        </p>
      )}
      {team?.state === "none" && (
        <>
          <form className="grid gap-3" onSubmit={(e) => send("", e)}>
            <input
              className={input}
              name="name"
              placeholder="Jamoa nomi"
              required
              minLength={2}
              maxLength={80}
            />
            <input
              className={input}
              name="city"
              placeholder="Shahar"
              required
              minLength={2}
              maxLength={80}
            />
            <button type="submit" className={button} disabled={busy}>
              Jamoa yaratish
            </button>
          </form>
          <form className="grid gap-3" onSubmit={(e) => send("/join", e)}>
            <input
              className={input}
              name="body"
              placeholder="Kapitandan olingan jamoa kodi"
              required
            />
            <button type="submit" className={button} disabled={busy}>
              A&apos;zolik uchun ariza yuborish
            </button>
          </form>
        </>
      )}
      {team?.state === "pending" && (
        <p className="text-stone-300">Arizangiz kapitan tasdig&apos;ini kutmoqda.</p>
      )}
      {team?.state === "active" && (
        <>
          {team.code && (
            <p className="text-stone-300">
              Taklif kodi: <code className="text-amber-300 select-all">{team.code}</code>
            </p>
          )}
          <h3 className="font-bold">Tarkib va arizalar</h3>
          <div className="grid gap-2">
            {team.members.map((m) => (
              <div key={m.id} className="flex gap-3 items-center flex-wrap">
                <span>{m.name}</span>
                {!m.approved &&
                  [true, false].map((a) => (
                    <button
                      key={String(a)}
                      type="button"
                      disabled={busy}
                      onClick={() => send(`/review/${m.id}?accept=${a}`)}
                      className={button}
                    >
                      {a ? "Qabul qilish" : "Rad etish"}
                    </button>
                  ))}
              </div>
            ))}
          </div>
          <h3 className="font-bold">Jamoa suhbati</h3>
          <div className="grid gap-3 max-h-80 overflow-y-auto pr-1">
            {team.posts.map((p) => (
              <p key={p.id} className="break-words text-sm">
                <b className="text-amber-300">{p.name}</b>{" "}
                {p.time && (
                  <span className="text-stone-400">
                    · {new Date(p.time).toLocaleString()}
                  </span>
                )}
                <br />
                {p.body}
              </p>
            ))}
          </div>
          <form className="flex gap-2" onSubmit={(e) => send("/chat", e)}>
            <input
              name="body"
              className={input}
              maxLength={500}
              placeholder="Xabar"
              required
            />
            <button type="submit" className={button} disabled={busy}>
              Yuborish
            </button>
          </form>
        </>
      )}
    </section>
  );
}
