import qa from "../data/qa.json";
import index from "../assets/embeddings.json";
import type { Language } from "../context/LanguageContext";
import { pipeline, type FeatureExtractionPipeline } from "@huggingface/transformers";

const THRESHOLD = 0.5;

let embedder: Promise<FeatureExtractionPipeline> | null = null;
const getEmbedder = () => (embedder ??= pipeline("feature-extraction", "Xenova/paraphrase-multilingual-MiniLM-L12-v2"));

type Row = { text: string; id: string; lang: Language; embedding: number[] };

const unit = (v: number[]) => {
	const norm = Math.sqrt(v.reduce((s, x) => s + x * x, 0));

	return norm === 0 ? v : v.map((x) => x / norm);
};

const rows = (index as Row[]).map((r) => ({ ...r, embedding: unit(r.embedding) }));

const dot = (a: number[], b: number[]) => a.reduce((p, c, i) => p + c * b[i], 0);

export async function findAnswer(text: string, lang: Language): Promise<string> {
	const embed = await getEmbedder();
	const out = await embed(text, { pooling: "mean", normalize: true });
	const query = Array.from(out.data as Float32Array);

	let best = rows[0];
	let bestScore = -Infinity;

	for (const row of rows) {
		const score = dot(query, row.embedding);
		if (score > bestScore) {
			bestScore = score;
			best = row;
		}
	}
	if (bestScore < THRESHOLD) return qa.fallback[lang];

	const item = qa.qa.find((q) => q.id === best.id);

	return item ? item.answer[best.lang] : qa.fallback[lang];
}
