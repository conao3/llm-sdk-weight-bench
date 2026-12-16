import subprocess, pathlib, shutil, json, re

BASE = pathlib.Path(".").resolve()
SRC = BASE / "cases"
if SRC.exists():
    shutil.rmtree(SRC)
SRC.mkdir()

WRANGLER = str(BASE / "node_modules/.bin/wrangler")
ESBUILD = str(BASE / "node_modules/.bin/esbuild")

CASES = {
    "bare-fetch-openai": '''type OpenAIResponse = {
  output?: Array<{ type?: string; content?: Array<{ type?: string; text?: string }> }>;
};

export function extractOutputText(data: OpenAIResponse): string {
  const texts: string[] = [];
  for (const item of data.output ?? []) {
    if (item.type !== "message") continue;
    for (const part of item.content ?? []) {
      if (part.type === "output_text" && typeof part.text === "string") {
        texts.push(part.text);
      }
    }
  }
  return texts.join("");
}

export default {
  async fetch(_req: Request, env: { OPENAI_API_KEY: string }): Promise<Response> {
    const res = await fetch("https://api.openai.com/v1/responses", {
      method: "POST",
      headers: { Authorization: `Bearer ${env.OPENAI_API_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({ model: "gpt-4.1", input: "hello" }),
    });
    if (!res.ok) return new Response("upstream error", { status: res.status });
    const data = (await res.json()) as OpenAIResponse;
    return Response.json({ text: extractOutputText(data) });
  },
};
''',
    "bare-fetch-both": '''type OpenAIResponse = {
  output?: Array<{ type?: string; content?: Array<{ type?: string; text?: string }> }>;
};

function extractOutputText(data: OpenAIResponse): string {
  const texts: string[] = [];
  for (const item of data.output ?? []) {
    if (item.type !== "message") continue;
    for (const part of item.content ?? []) {
      if (part.type === "output_text" && typeof part.text === "string") {
        texts.push(part.text);
      }
    }
  }
  return texts.join("");
}

export default {
  async fetch(req: Request, env: { OPENAI_API_KEY: string; ANTHROPIC_API_KEY: string }): Promise<Response> {
    if (new URL(req.url).pathname === "/claude") {
      const res = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "x-api-key": env.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json" },
        body: JSON.stringify({ model: "claude-sonnet-4-5-20250929", max_tokens: 1024, messages: [{ role: "user", content: "hello" }] }),
      });
      if (!res.ok) return new Response("upstream error", { status: res.status });
      const data = (await res.json()) as { content?: Array<{ type?: string; text?: string }> };
      const first = data.content?.[0];
      return Response.json({ text: first && first.type === "text" && typeof first.text === "string" ? first.text : "" });
    }
    const res = await fetch("https://api.openai.com/v1/responses", {
      method: "POST",
      headers: { Authorization: `Bearer ${env.OPENAI_API_KEY}`, "Content-Type": "application/json" },
      body: JSON.stringify({ model: "gpt-4.1", input: "hello" }),
    });
    if (!res.ok) return new Response("upstream error", { status: res.status });
    const data = (await res.json()) as OpenAIResponse;
    return Response.json({ text: extractOutputText(data) });
  },
};
''',
    "openai-sdk": '''import OpenAI from "openai";

export default {
  async fetch(_req: Request, env: { OPENAI_API_KEY: string }): Promise<Response> {
    const client = new OpenAI({ apiKey: env.OPENAI_API_KEY });
    const resp = await client.responses.create({ model: "gpt-4.1", input: "hello" });
    return Response.json({ text: resp.output_text });
  },
};
''',
    "anthropic-sdk": '''import Anthropic from "@anthropic-ai/sdk";

export default {
  async fetch(_req: Request, env: { ANTHROPIC_API_KEY: string }): Promise<Response> {
    const client = new Anthropic({ apiKey: env.ANTHROPIC_API_KEY });
    const msg = await client.messages.create({
      model: "claude-sonnet-4-5-20250929",
      max_tokens: 1024,
      messages: [{ role: "user", content: "hello" }],
    });
    const first = msg.content[0];
    return Response.json({ text: first && first.type === "text" ? first.text : "" });
  },
};
''',
    "google-genai-sdk": '''import { GoogleGenAI } from "@google/genai";

export default {
  async fetch(_req: Request, env: { GEMINI_API_KEY: string }): Promise<Response> {
    const ai = new GoogleGenAI({ apiKey: env.GEMINI_API_KEY });
    const resp = await ai.models.generateContent({ model: "gemini-2.5-flash", contents: "hello" });
    return Response.json({ text: resp.text ?? "" });
  },
};
''',
    "openai+anthropic-sdk": '''import OpenAI from "openai";
import Anthropic from "@anthropic-ai/sdk";

export default {
  async fetch(req: Request, env: { OPENAI_API_KEY: string; ANTHROPIC_API_KEY: string }): Promise<Response> {
    if (new URL(req.url).pathname === "/claude") {
      const client = new Anthropic({ apiKey: env.ANTHROPIC_API_KEY });
      const msg = await client.messages.create({
        model: "claude-sonnet-4-5-20250929",
        max_tokens: 1024,
        messages: [{ role: "user", content: "hello" }],
      });
      const first = msg.content[0];
      return Response.json({ text: first && first.type === "text" ? first.text : "" });
    }
    const client = new OpenAI({ apiKey: env.OPENAI_API_KEY });
    const resp = await client.responses.create({ model: "gpt-4.1", input: "hello" });
    return Response.json({ text: resp.output_text });
  },
};
''',
    "all-three-official": '''import OpenAI from "openai";
import Anthropic from "@anthropic-ai/sdk";
import { GoogleGenAI } from "@google/genai";

export default {
  async fetch(req: Request, env: { OPENAI_API_KEY: string; ANTHROPIC_API_KEY: string; GEMINI_API_KEY: string }): Promise<Response> {
    const p = new URL(req.url).pathname;
    if (p === "/claude") {
      const c = new Anthropic({ apiKey: env.ANTHROPIC_API_KEY });
      const msg = await c.messages.create({ model: "claude-sonnet-4-5-20250929", max_tokens: 1024, messages: [{ role: "user", content: "hello" }] });
      const first = msg.content[0];
      return Response.json({ text: first && first.type === "text" ? first.text : "" });
    }
    if (p === "/gemini") {
      const ai = new GoogleGenAI({ apiKey: env.GEMINI_API_KEY });
      const resp = await ai.models.generateContent({ model: "gemini-2.5-flash", contents: "hello" });
      return Response.json({ text: resp.text ?? "" });
    }
    const c = new OpenAI({ apiKey: env.OPENAI_API_KEY });
    const resp = await c.responses.create({ model: "gpt-4.1", input: "hello" });
    return Response.json({ text: resp.output_text });
  },
};
''',
    "vercel-ai-openai": '''import { generateText } from "ai";
import { createOpenAI } from "@ai-sdk/openai";

export default {
  async fetch(_req: Request, env: { OPENAI_API_KEY: string }): Promise<Response> {
    const openai = createOpenAI({ apiKey: env.OPENAI_API_KEY });
    const { text } = await generateText({ model: openai("gpt-4.1"), prompt: "hello" });
    return Response.json({ text });
  },
};
''',
    "vercel-ai-anthropic": '''import { generateText } from "ai";
import { createAnthropic } from "@ai-sdk/anthropic";

export default {
  async fetch(_req: Request, env: { ANTHROPIC_API_KEY: string }): Promise<Response> {
    const anthropic = createAnthropic({ apiKey: env.ANTHROPIC_API_KEY });
    const { text } = await generateText({ model: anthropic("claude-sonnet-4-5-20250929"), prompt: "hello" });
    return Response.json({ text });
  },
};
''',
    "vercel-ai-both": '''import { generateText } from "ai";
import { createOpenAI } from "@ai-sdk/openai";
import { createAnthropic } from "@ai-sdk/anthropic";

export default {
  async fetch(req: Request, env: { OPENAI_API_KEY: string; ANTHROPIC_API_KEY: string }): Promise<Response> {
    const model = new URL(req.url).pathname === "/claude"
      ? createAnthropic({ apiKey: env.ANTHROPIC_API_KEY })("claude-sonnet-4-5-20250929")
      : createOpenAI({ apiKey: env.OPENAI_API_KEY })("gpt-4.1");
    const { text } = await generateText({ model, prompt: "hello" });
    return Response.json({ text });
  },
};
''',
    "vercel-ai-both+tool+zod": '''import { generateText, tool } from "ai";
import { createOpenAI } from "@ai-sdk/openai";
import { createAnthropic } from "@ai-sdk/anthropic";
import { z } from "zod";

export default {
  async fetch(req: Request, env: { OPENAI_API_KEY: string; ANTHROPIC_API_KEY: string }): Promise<Response> {
    const weather = tool({
      description: "Get weather",
      inputSchema: z.object({ city: z.string() }),
      execute: async ({ city }) => ({ city, temp: 20 }),
    });
    const model = new URL(req.url).pathname === "/claude"
      ? createAnthropic({ apiKey: env.ANTHROPIC_API_KEY })("claude-sonnet-4-5-20250929")
      : createOpenAI({ apiKey: env.OPENAI_API_KEY })("gpt-4.1");
    const { text } = await generateText({ model, prompt: "hello", tools: { weather } });
    return Response.json({ text });
  },
};
''',
}

def pkg_of(path):
    parts = path.split("/")
    if ".pnpm" in parts:
        idx = parts.index("node_modules", 1)
        real = parts[idx+1:]
    elif "node_modules" in parts:
        idx = parts.index("node_modules")
        real = parts[idx+1:]
    else:
        return "(user)"
    return real[0] if not real[0].startswith("@") else "/".join(real[:2])

def parse_upload(out):
    m = re.search(r"Total Upload:\s*([\d.]+)\s*KiB\s*/\s*gzip:\s*([\d.]+)\s*KiB", out)
    return (float(m.group(1)), float(m.group(2))) if m else (None, None)

results = []
for name, code in CASES.items():
    entry = SRC / f"{name}.ts"
    entry.write_text(code)
    rec = {"name": name}
    for mode, extra in [("default", []), ("minified", ["--minify"])]:
        outdir = BASE / "out" / f"{name}-{mode}"
        if outdir.exists():
            shutil.rmtree(outdir)
        r = subprocess.run(
            [WRANGLER, "deploy", str(entry), "--name", f"bench-{name.replace('+', '-')}", "--compatibility-date", "2026-12-01", "--dry-run", "--outdir", str(outdir)] + extra,
            cwd=BASE, capture_output=True, text=True, env={**subprocess.os.environ, "WRANGLER_HIDE_BANNER": "true"}
        )
        raw_kib, gz_kib = parse_upload(r.stdout + "\n" + r.stderr)
        if raw_kib is None:
            print("ERR", name, mode, (r.stdout + r.stderr)[-500:])
            raise SystemExit(1)
        rec[f"{mode}_raw_kib"] = raw_kib
        rec[f"{mode}_gzip_kib"] = gz_kib

    # Exact esbuild --metafile byte attribution (minified, browser/worker-like esm)
    meta_path = BASE / "out" / f"{name}.meta.json"
    js_path = BASE / "out" / f"{name}.esbuild.js"
    subprocess.run(
        [ESBUILD, str(entry), "--bundle", "--minify", "--format=esm", "--platform=browser", "--conditions=workerd,worker,browser", f"--outfile={js_path}", f"--metafile={meta_path}"],
        cwd=BASE, check=True, capture_output=True
    )
    meta = json.loads(meta_path.read_text())
    out_info = next(iter(meta["outputs"].values()))
    by_pkg = {}
    by_sub = {}
    for inp, info in out_info["inputs"].items():
        b = info["bytesInOutput"]
        p = pkg_of(inp)
        by_pkg[p] = by_pkg.get(p, 0) + b
        if p in ("openai", "@anthropic-ai/sdk"):
            # track resources/<top> vs core/lib
            m = re.search(r"resources/([^/]+)", inp)
            key = f"resources/{m.group(1)}" if m else "core/lib"
            by_sub[key] = by_sub.get(key, 0) + b
    rec["esbuild_min_bytes"] = out_info["bytes"]
    rec["by_pkg_bytes"] = dict(sorted(by_pkg.items(), key=lambda x: -x[1])[:8])
    if by_sub:
        rec["sdk_sub_bytes"] = dict(sorted(by_sub.items(), key=lambda x: -x[1])[:10])
    results.append(rec)
    print(f"{name:24s} | raw: {rec['default_raw_kib']:7.2f} KiB (gz {rec['default_gzip_kib']:6.2f}) | min: {rec['minified_raw_kib']:7.2f} KiB (gz {rec['minified_gzip_kib']:6.2f}) | top: {list(rec['by_pkg_bytes'].items())[:3]}", flush=True)

(BASE / "results.json").write_text(json.dumps(results, indent=2))
