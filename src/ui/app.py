import json, os, re, time
from contextlib import nullcontext
import pandas as pd
import streamlit as st

MODEL_ID = "Qwen/Qwen2.5-Coder-3B-Instruct"
ADAPTER_PATH = os.environ.get("GRAPHRL_ADAPTER", "sft20k_adapter")
BENCH_FILE = "reports/evaluation/base_vs_sft20k_20.jsonl"

st.set_page_config(page_title="GraphRL-Cypher", page_icon="🧠", layout="wide")

SAMPLE_SCHEMA = """(:Product {
  productName: STRING,
  unitsOnOrder: INTEGER,
  unitPrice: FLOAT,
  categoryName: STRING
})
(:Category { categoryName: STRING })
(:Supplier { supplierName: STRING, country: STRING })
(:Product)-[:PART_OF]->(:Category)
(:Supplier)-[:SUPPLIES]->(:Product)
"""

SAMPLE_PRODUCTS = [
    {"productName":"Chai","unitsOnOrder":39,"unitPrice":18.0,"categoryName":"Beverages","supplierName":"Exotic Liquids"},
    {"productName":"Chang","unitsOnOrder":17,"unitPrice":19.0,"categoryName":"Beverages","supplierName":"Exotic Liquids"},
    {"productName":"Aniseed Syrup","unitsOnOrder":13,"unitPrice":10.0,"categoryName":"Condiments","supplierName":"Exotic Liquids"},
    {"productName":"Chef Anton Cajun Seasoning","unitsOnOrder":53,"unitPrice":22.0,"categoryName":"Condiments","supplierName":"New Orleans Cajun"},
    {"productName":"Ikura","unitsOnOrder":31,"unitPrice":31.0,"categoryName":"Seafood","supplierName":"Tokyo Traders"},
    {"productName":"Tofu","unitsOnOrder":35,"unitPrice":23.25,"categoryName":"Produce","supplierName":"Mayumi"}
]

SEED_CYPHER = """CREATE (:Product {productName:'Chai', unitsOnOrder:39, unitPrice:18.0, categoryName:'Beverages'});
CREATE (:Product {productName:'Chef Anton Cajun Seasoning', unitsOnOrder:53, unitPrice:22.0, categoryName:'Condiments'});
CREATE (:Product {productName:'Ikura', unitsOnOrder:31, unitPrice:31.0, categoryName:'Seafood'});
MATCH (p:Product) RETURN p.productName, p.unitsOnOrder ORDER BY p.unitsOnOrder DESC LIMIT 5;"""

def clean_text(s):
    s = "" if s is None else str(s)
    s = s.replace("\\n", "\n")
    s = re.sub(r"```(?:cypher)?", "", s, flags=re.I).replace("```", "")
    return s.split("###")[0].strip()

def make_prompt(schema, question):
    return f"""### Task
Generate only a Neo4j Cypher query from the graph schema and question.

### Schema
{schema}

### Question
{question}

### Cypher
"""

@st.cache_data
def load_benchmark():
    rows = []
    if os.path.exists(BENCH_FILE):
        with open(BENCH_FILE, "r", encoding="utf-8") as f:
            for line in f:
                rows.append(json.loads(line))
    return rows

@st.cache_resource(show_spinner=False)
def load_model_once():
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
    from peft import PeftModel
    if not torch.cuda.is_available():
        raise RuntimeError("Live 4-bit generation requires a CUDA GPU.")
    bnb = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,
        bnb_4bit_use_double_quant=True,
    )
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    base = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        quantization_config=bnb,
        device_map="auto",
    )
    model = PeftModel.from_pretrained(base, ADAPTER_PATH)
    model.eval()
    return tok, model

def generate_cypher(tok, model, schema, question, use_adapter=True):
    import torch
    prompt = make_prompt(schema, question)
    inputs = tok(prompt, return_tensors="pt", truncation=True, max_length=4096)
    inputs = {k: v.to(model.device) for k, v in inputs.items()}
    ctx = nullcontext()
    if not use_adapter:
        try:
            ctx = model.disable_adapter()
        except Exception:
            ctx = nullcontext()
    with torch.no_grad():
        with ctx:
            out = model.generate(
                **inputs,
                max_new_tokens=180,
                do_sample=False,
                pad_token_id=tok.eos_token_id,
            )
    new_tokens = out[0, inputs["input_ids"].shape[1]:]
    return clean_text(tok.decode(new_tokens, skip_special_tokens=True))

def run_sample_graph(cypher, question):
    df = pd.DataFrame(SAMPLE_PRODUCTS)
    q = (cypher + " " + question).lower()
    if "unitsonorder" in q or "units on order" in q or "most units" in q:
        m = re.search(r"limit\s+(\d+)", cypher, re.I)
        n = int(m.group(1)) if m else 5
        n = max(1, min(n, 10))
        return df.sort_values("unitsOnOrder", ascending=False).head(n)[["productName","unitsOnOrder"]]
    if "beverages" in q:
        return df[df["categoryName"]=="Beverages"][["productName","categoryName","unitsOnOrder"]]
    if "supplier" in q:
        return df[["supplierName","productName","categoryName"]].sort_values("supplierName")
    if "category" in q:
        return df.groupby("categoryName").size().reset_index(name="productCount")
    return df[["productName","categoryName","unitsOnOrder","unitPrice"]]

st.title("🧠 GraphRL-Cypher")
st.caption("Qwen2.5-Coder-3B + SFT-20k LoRA adapter for Text2Cypher")

a,b,c,d = st.columns(4)
a.metric("Base char similarity (N=20)", "0.3204")
b.metric("SFT char similarity (N=20)", "0.6674", "+0.3470")
c.metric("Training rows", "20,000")
d.metric("Training time", "4h 22m")

st.info(
    "Live generation loads Qwen/Qwen2.5-Coder-3B-Instruct through Transformers "
    "and attaches the LoRA adapter in sft20k_adapter/. A CUDA GPU is required. "
    "The 20-row benchmark is character similarity, not execution accuracy."
)

tab1, tab2, tab3 = st.tabs(["📊 Benchmark", "🤖 Live chatbox", "🕸️ Sample graph execution"])

rows = load_benchmark()

with tab1:
    st.subheader("Benchmark: Base vs fine-tuned")
    if not rows:
        st.error("Missing reports/evaluation/base_vs_sft20k_20.jsonl")
    else:
        labels = [f"Example {r['idx']} | Base {r['base_similarity']} → SFT {r['sft_similarity']}" for r in rows]
        i = st.selectbox("Choose example", range(len(rows)), format_func=lambda x: labels[x])
        r = rows[i]
        st.write("**Question:**", r["question"])
        with st.expander("Schema"):
            st.code(clean_text(r.get("schema","")), language="text")
        x,y,z = st.columns(3)
        x.markdown("### Gold ✅"); x.code(clean_text(r["gold"]), language="cypher")
        y.markdown("### Base Qwen"); y.code(clean_text(r["base"]), language="cypher")
        z.markdown("### Fine-tuned 🔥"); z.code(clean_text(r["sft20k"]), language="cypher")

with tab2:
    st.subheader("Live Base vs Fine-tuned generation")
    schema = st.text_area("Graph schema", SAMPLE_SCHEMA, height=220)
    question = st.text_input("Question", "List the top 5 products with the most units on order.")
    if st.button("Generate both outputs", type="primary"):
        with st.spinner("Loading model and generating. First run may take time."):
            tok, model = load_model_once()
            t0 = time.time()
            base_out = generate_cypher(tok, model, schema, question, use_adapter=False)
            sft_out = generate_cypher(tok, model, schema, question, use_adapter=True)
        x,y = st.columns(2)
        x.markdown("### Base Qwen output"); x.code(base_out, language="cypher")
        y.markdown("### Fine-tuned output"); y.code(sft_out, language="cypher")
        st.success(f"Done in {time.time()-t0:.1f}s")

with tab3:
    st.subheader("Generated Cypher → illustrative sample result")
    st.warning(
        "This tab uses hard-coded Pandas rows and a small keyword mapper. It does "
        "not parse or execute the generated Cypher and it does not connect to Neo4j."
    )
    with st.expander("Seed Cypher preview"):
        st.code(SEED_CYPHER, language="cypher")
    st.dataframe(pd.DataFrame(SAMPLE_PRODUCTS), use_container_width=True)
    gq = st.text_input("Graph question", "List the top 5 products with the most units on order.")
    if st.button("Generate SFT Cypher and map to sample rows", type="primary"):
        with st.spinner("Generating with fine-tuned adapter."):
            tok, model = load_model_once()
            cypher = generate_cypher(tok, model, SAMPLE_SCHEMA, gq, use_adapter=True)
        st.markdown("### Generated Cypher")
        st.code(cypher, language="cypher")
        st.markdown("### Result table")
        st.dataframe(run_sample_graph(cypher, gq), use_container_width=True)
