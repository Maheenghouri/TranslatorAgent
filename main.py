import streamlit as st
from deep_translator import GoogleTranslator

# ---------- App Setup ----------
st.set_page_config(page_title="Translator Agent 🌐", layout="wide")
st.title("🌐 Translator Agent")
st.caption("Translate text between many languages. Powered by deep-translator (Google Translate backend).")

# ---------- Supported Languages ----------
tmp = GoogleTranslator(source="auto", target="en")
SUPPORTED = tmp.get_supported_languages(as_dict=True)
NAME_TO_CODE_CANON = {name.title(): code for name, code in SUPPORTED.items()}
CODE_TO_NAME_CANON = {code: name.title() for name, code in SUPPORTED.items()}
AUTO = "Auto Detect"
ss = st.session_state

# ---------- Session defaults ----------
if "source_name" not in ss: ss.source_name = AUTO
if "target_name" not in ss: ss.target_name = "Urdu" if "Urdu" in NAME_TO_CODE_CANON else list(NAME_TO_CODE_CANON.keys())[0]
if "input_text"  not in ss: ss.input_text  = ""
if "output_text" not in ss: ss.output_text = ""

# ---------- APPLY PENDING SWAP (must happen BEFORE widgets are created) ----------
if ss.pop("pending_swap_text_to_input", False):
    # move previous output back to input (if any) and clear output
    if ss.get("output_text", "").strip():
        ss.input_text = ss.output_text
        ss.output_text = ""

# ---------- Helpers ----------
def translate_label(s: str, target_code: str) -> str:
    try: return GoogleTranslator(source="en", target=target_code).translate(s)
    except Exception: return s

def build_localized_name_lists(localize: bool, target_code: str):
    base = sorted(NAME_TO_CODE_CANON.keys())
    if localize:
        localized = {n: translate_label(n, target_code) for n in base}
        target_display = [n for n, _ in sorted(localized.items(), key=lambda x: x[1].lower())]
        source_display = [AUTO] + target_display
        return source_display, target_display, localized
    return [AUTO] + base, base, None

def get_code_from_choice(choice: str, localized_map: dict | None):
    if choice == AUTO: return "auto"
    if localized_map and choice in localized_map.values():
        rev = {v: k for k, v in localized_map.items()}
        choice = rev.get(choice, choice)
    return NAME_TO_CODE_CANON[choice]

def get_display_name_from_code(code: str, localized_map: dict | None):
    name = CODE_TO_NAME_CANON.get(code, code)
    return localized_map.get(name, name) if localized_map else name

# ---------- UI Controls ----------
text = st.text_area("Enter text", key="input_text", height=160, placeholder="Type or paste text here…")

with st.sidebar:
    st.subheader("Settings")
    localize_labels = st.checkbox("Localize language names to target language", value=False)
    st.caption("Provider: Google (via deep-translator)")

target_code_for_labels = NAME_TO_CODE_CANON.get(ss.target_name, "en")
source_names_display, target_names_display, localized_map = build_localized_name_lists(localize_labels, target_code_for_labels)

col1, col2, col3 = st.columns([1, 1, 0.55])
with col1:
    ss.source_name = st.selectbox(
        "Source language",
        source_names_display,
        index=source_names_display.index(ss.source_name) if ss.source_name in source_names_display else 0,
        key="source_select",
    )
with col2:
    ss.target_name = st.selectbox(
        "Target language",
        target_names_display,
        index=target_names_display.index(ss.target_name) if ss.target_name in target_names_display else 0,
        key="target_select",
    )
with col3:
    if st.button("⇄ Swap", use_container_width=True):
        # swap languages first
        if ss.source_name == AUTO:
            ss.source_name = ss.target_name
        else:
            ss.source_name, ss.target_name = ss.target_name, ss.source_name
        # schedule moving text on the NEXT run (before widgets render)
        ss.pending_swap_text_to_input = True
        st.rerun()

# ---------- Translate ----------
if st.button("Translate"):
    if not ss.input_text.strip():
        st.warning("Please enter some text first.")
    else:
        try:
            src_code  = get_code_from_choice(ss.source_name, localized_map)
            dest_code = get_code_from_choice(ss.target_name, localized_map)
            ss.output_text = GoogleTranslator(source=src_code, target=dest_code).translate(ss.input_text)

            src_disp = get_display_name_from_code("auto" if src_code == "auto" else src_code, localized_map)
            tgt_disp = get_display_name_from_code(dest_code, localized_map)
            st.success(f"Detected/source: **{src_disp}** → Target: **{tgt_disp}**")
        except Exception as e:
            st.error(f"⚠️ Translation failed: {e}")

st.text_area("Translated text", ss.output_text, height=160, key="output_box", disabled=False)

with st.expander("ℹ️ Tips"):
    st.write(
        "- **Swap** ab text ko input me laane ke liye flag set karta hai aur next run se pehle apply hota hai (no StreamlitAPIException).\n"
        "- Agar still error aaye, make sure you replaced the whole file and saved it."
    )
