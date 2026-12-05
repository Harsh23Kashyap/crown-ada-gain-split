// Loads public/data.json, which build/project_data.py writes from validated results only.
export type VariantKey = "ff" | "fa" | "af" | "aa";

export interface CaseRow {
  test_index: number;
  label: number;
  target: number;
  eps: Record<VariantKey, number>;
  final_pass_share: number;
  intermediate_share: number;
  unstable_layer2: { fastlin: number; ada: number };
  width_layer2: { fastlin: number; ada: number };
}

export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: { id: string; text: string; label: string; display_values: string[] }[];
  cohort: { images_used: number; final_pass_share: number; final_pass_share_ci95: [number, number]; intermediate_share: number };
  cases: CaseRow[];
  default_case: number;
  compare_case: number;
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  if (data.schema !== 1 || !Array.isArray(data.claims) || !Array.isArray(data.cases) || data.cases.length === 0 || !data.cohort) {
    throw new Error("unexpected data shape");
  }
  return data;
}
