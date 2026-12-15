import os
import random
import pandas as pd
import streamlit as st
from currency_utils import (
    CURRENCY_META,
    convert_from_usd,
    format_usd_price,
    format_usd_range,
    get_usd_rates,
)
from niche_repository import NicheRepository
from experience_generator import (
    generate_template_experience_graph,
    generate_llm_experience_graph,
)
from local_collab_exchange import LocalCollabExchange

st.set_page_config(
    page_title="Apexmorph Adaptive Experience Studio",
    page_icon="⚡",
    layout="wide",
)

repo = NicheRepository()
exchange = LocalCollabExchange()

# --- SIDEBAR CURRENCY & ENGINE SETTINGS ---
fx_rates = get_usd_rates()
currency_codes = list(CURRENCY_META.keys())

st.sidebar.title("⚡ Apexmorph ADX")
selected_currency = st.sidebar.selectbox(
    "Display / Checkout Currency",
    currency_codes,
    index=currency_codes.index("USD"),
    format_func=lambda code: CURRENCY_META[code]["label"],
)
if selected_currency != "USD":
    st.sidebar.caption(
        f"Live FX: 1 USD = {format_usd_price(1.0, selected_currency, fx_rates, show_usd_ref=False)}"
    )

MODE_USD_TIERS = {
    "convert_b2b": (150.0, 250.0, "/mo"),
    "creator_pro": (19.0, 39.0, "/mo"),
    "creator_hype": (0.0, 0.0, "/mo"),
}

def _build_mode_badge(mode_key: str) -> str:
    low_u, high_u, suf = MODE_USD_TIERS[mode_key]
    if mode_key == "convert_b2b":
        return f"Commercial SaaS · {format_usd_range(low_u, high_u, suf, selected_currency, fx_rates)}"
    if mode_key == "creator_pro":
        return f"Freemium → {format_usd_range(low_u, high_u, suf, selected_currency, fx_rates)} Pro + Brand Kit"
    zero_str = format_usd_price(0.0, selected_currency, fx_rates, show_usd_ref=False)
    return f"{zero_str}{suf} Upfront · 10% Platform Take-Rate"

PRODUCT_MODES = {
    "🏢 Apexmorph Convert (Coaches, IG Sellers & Local Businesses)": {
        "key": "convert_b2b",
        "tagline": "Self-learning landing pages, DM/Reel intent routing & Pay-Per-Sale Local Creator Deals.",
        "niches": ["coach.fitness", "ig_seller.skincare", "local.salon"],
        "exchange_focus": "business",
    },
    "🎓 Apexmorph Creator OS (Educators, Reviewers & Digital Sellers)": {
        "key": "creator_pro",
        "tagline": "Adaptive Smart-Bio storefronts, automated template shelves & Live Verified Brand Media Kits.",
        "niches": ["creator.educator"],
        "exchange_focus": "creator",
    },
    "🔥 Apexmorph Hype / Drop (Dancers, Skit Makers & Vibe Creators)": {
        "key": "creator_hype",
        "tagline": "Reel outfit/catchphrase drops, fan shoutouts & 1-tap Local Cafe/Salon Skit Deals.",
        "niches": ["creator.entertainment"],
        "exchange_focus": "creator",
    },
}

# Seed demo pages on first boot using USD base prices
SEED_PAGES_USD = [
    ("coach_aria_fit", "Coach Aria Fit", "coach.fitness", "90-Day Sustainable Fat Loss & Strength Coaching", 99.0, " / 90 Days", False),
    ("glowveda_skin", "Glowveda Botanicals", "ig_seller.skincare", "21-Day Niacinamide + Centella Barrier Repair Kit", 19.0, " Kit", True),
    ("aura_studio_hk", "Aura Skin & Hair Studio", "local.salon", "Signature Hydra-Glow Facial + Free Scalp Scan", 24.0, " First Visit", True),
    ("arjun_tech_vault", "Arjun AI & Tech", "creator.educator", "Creator Automation Templates, Studio Gear & Verified Media Kit", 9.0, " Vault Pack", True),
    ("riya_dances_vibe", "Riya Dances & Skits", "creator.entertainment", "Viral Dance Reels, Custom Fan Roasts & Local Cafe Skits", 5.0, " Fan Shoutout", True),
]

if not repo.list_pages():
    for pid, bname, npath, offer, price_usd, price_suffix, disc in SEED_PAGES_USD:
        formatted_price = f"{format_usd_price(price_usd, selected_currency, fx_rates, show_usd_ref=False)}{price_suffix}"
        repo.register_page(
            generate_template_experience_graph(
                pid, bname, npath, offer, formatted_price, disc, repo.get_niche_priors(npath),
                currency=selected_currency, fx_rates=fx_rates,
            )
        )

selected_mode_label = st.sidebar.selectbox(
    "Product Doorway (Customer View)",
    list(PRODUCT_MODES.keys()),
    index=0,
)
mode_cfg = PRODUCT_MODES[selected_mode_label]
pricing_badge = _build_mode_badge(mode_cfg["key"])
st.sidebar.info(f"**{pricing_badge}**\n\n{mode_cfg['tagline']}")

st.sidebar.divider()
all_pages = repo.list_pages()
filtered_pages = [
    pid for pid in all_pages
    if repo.get_page(pid)["niche_path"] in mode_cfg["niches"]
]
if not filtered_pages:
    filtered_pages = all_pages

active_page_id = st.sidebar.selectbox("Active Hosted Page", filtered_pages, index=0)
active_page = repo.get_page(active_page_id)

if active_page:
    imp = active_page["stats"]["impressions"]
    conv = active_page["stats"]["conversions"]
    cvr = (conv / imp * 100) if imp > 0 else 0.0
    st.sidebar.metric("Page Live CVR", f"{cvr:.1f}%", f"{conv} / {imp} visits")

with st.sidebar.expander("⚙️ Engine & LLM Settings"):
    api_key = st.text_input(
        "OpenRouter API Key (Optional)",
        value=os.getenv("OPENROUTER_API_KEY", ""),
        type="password",
    )
    model_id = st.text_input("Priming Model ID", value="google/gemini-4-hydrogen")
    if st.button("🔄 Reset All Demo Data & Priors", use_container_width=True):
        repo.reset_to_defaults()
        exchange.reset_defaults()
        st.rerun()

# --- HEADER ---
st.title(selected_mode_label)
st.caption("3-Level Learning Engine: Individual Visitor Memory · Client Page Bandit · Shared Cross-Client Niche Repository")

tab_sim, tab_collab, tab_build, tab_repo, tab_cortex = st.tabs([
    "📱 Live Adaptive Page & Simulator",
    "🤝 Local Creator–Business Deal Exchange",
    "🏗️ Create & Publish New Page",
    "🧠 Shared Niche Repository",
    "💬 Cortex & Observability",
])

# ==============================================================================
# TAB 1: LIVE ADAPTIVE PAGE & STREAM-BASED SIMULATOR
# ==============================================================================
with tab_sim:
    if not active_page:
        st.info("Create a page in Tab 3 first.")
    else:
        col_ctrl, col_phone, col_trace = st.columns([1.05, 1.35, 1.15])

        with col_ctrl:
            st.subheader("1. Visitor Identity & Stream Signals")
            visitor_ids = list(repo.state.get("visitor_profiles", {}).keys())
            visitor_id = st.selectbox(
                "Visitor Profile (Individual Memory)",
                visitor_ids,
                format_func=lambda vid: f"{repo.state['visitor_profiles'][vid]['label']} ({vid})",
            )
            v_prof = repo.get_visitor_profile(visitor_id)
            st.caption(
                f"🧠 Memory: `visits={v_prof.get('visits', 0)}` · `conversions={v_prof.get('conversions', 0)}` · "
                f"`friction={v_prof.get('preferred_friction') or 'none'}`"
            )

            traffic_source = st.selectbox(
                "Incoming Traffic Source",
                [
                    "Instagram Reel / Short Hook (?intent=reel_hook)",
                    "ManyChat DM Link (?intent=dm_link)",
                    "Brand / Sponsor Manager Visit (?mode=brand_sponsor)",
                    "Direct Bio Link (Cold Visitor)",
                    "Local Geo-Ad / Offer Click (?intent=offer)",
                ],
            )
            intent_map = {
                "Instagram Reel / Short Hook (?intent=reel_hook)": "reel_hook",
                "ManyChat DM Link (?intent=dm_link)": "dm_link",
                "Brand / Sponsor Manager Visit (?mode=brand_sponsor)": "brand_sponsor",
                "Direct Bio Link (Cold Visitor)": "general",
                "Local Geo-Ad / Offer Click (?intent=offer)": "offer",
            }
            hesitating = st.toggle("Simulate Live Price Hesitation (>8–12s dwell)", value=False)
            explore_mode = st.toggle("Contextual Bandit Exploration (Thompson Sampling)", value=True)

            elicit_state_key = f"elicit_{active_page_id}_{visitor_id}"
            if elicit_state_key not in st.session_state:
                st.session_state[elicit_state_key] = None

            if st.button("Clear Micro-Elicit Selection", use_container_width=True):
                st.session_state[elicit_state_key] = None
                st.rerun()

            context = {
                "visitor_id": visitor_id,
                "traffic_source": traffic_source,
                "intent_tag": intent_map[traffic_source],
                "hesitating_on_price": hesitating,
                "micro_elicit_choice": st.session_state[elicit_state_key],
            }

            selected, traces = repo.select_adaptive_experience(
                active_page, context, explore=explore_mode
            )

            st.divider()
            st.subheader("2. Log Visitor Outcome")
            c_btn1, c_btn2 = st.columns(2)
            with c_btn1:
                if st.button("✅ Converted / Booked", type="primary", use_container_width=True):
                    repo.record_outcome(active_page_id, selected, True, context, traces)
                    st.toast("Conversion logged across Visitor Memory, Page & Niche Repository!")
                    st.rerun()
            with c_btn2:
                if st.button("❌ Bounced", use_container_width=True):
                    repo.record_outcome(active_page_id, selected, False, context, traces)
                    st.toast("Bounce logged across Visitor Memory, Page & Niche Repository.")
                    st.rerun()

            st.divider()
            st.subheader("3. Synthetic Audience Stress-Test")
            if st.button("🚀 Run 40 Synthetic Visitors (Auto-Learn)", use_container_width=True):
                traffic_opts = list(intent_map.keys())
                for _ in range(40):
                    t_src = random.choice(traffic_opts)
                    hes = random.choice([True, False])
                    ctx = {
                        "visitor_id": visitor_id,
                        "traffic_source": t_src,
                        "intent_tag": intent_map[t_src],
                        "hesitating_on_price": hes,
                        "micro_elicit_choice": None,
                    }
                    sel, tr = repo.select_adaptive_experience(active_page, ctx, explore=True)
                    true_prob = (sel["hero"]["alpha"] / (sel["hero"]["alpha"] + sel["hero"]["beta"])) * 0.55
                    if hes and sel["cta"].get("friction") == "low":
                        true_prob += 0.14
                    did_convert = random.random() < min(true_prob, 0.68)
                    repo.record_outcome(active_page_id, sel, did_convert, ctx, tr)
                st.success("40 synthetic sessions completed! Visitor memory, page & niche priors updated.")
                st.rerun()

        with col_phone:
            st.subheader("Live Mobile Storefront / Smart-Bio")
            with st.container(border=True):
                st.caption(f"🌐 `https://{active_page['page_id']}.apexmorph.app` · Visitor: `{visitor_id}`")
                st.markdown(f"### {selected['hero']['headline']}")
                st.write(selected["hero"]["subhead"])

                me = active_page["blocks"]["micro_elicit"]
                st.info(f"**⚡ Quick Match (Micro-Elicit):** {me['question']}")
                me_cols = st.columns(len(me["options"]))
                for idx, opt in enumerate(me["options"]):
                    with me_cols[idx]:
                        is_active = (
                            st.session_state[elicit_state_key]
                            and st.session_state[elicit_state_key]["label"] == opt["label"]
                        )
                        btn_label = f"✓ {opt['label']}" if is_active else opt["label"]
                        if st.button(btn_label, key=f"me_{active_page_id}_{visitor_id}_{idx}", use_container_width=True):
                            st.session_state[elicit_state_key] = opt
                            repo.record_micro_elicit_memory(visitor_id, opt)
                            st.rerun()

                st.markdown("---")
                st.markdown("**Verified Social Proof / Media Kit Signal**")
                st.success(selected["proof"]["quote"])

                if selected["show_reassurance"]:
                    st.warning(f"🛡️ {selected['reassurance_text']}")

                st.markdown("---")
                st.button(
                    f"👉 {selected['cta']['label']}",
                    key="rendered_cta_preview",
                    type="primary",
                    use_container_width=True,
                )

        with col_trace:
            st.subheader("Observability & Decision Trace")
            st.caption("Every DOM mutation is deterministic, policy-checked, and auditable:")
            for step_i, t in enumerate(traces, 1):
                st.markdown(f"**{step_i}.** {t}")

            st.divider()
            st.markdown("**Active Block Bandit Weights (`α` Wins / `β` Misses)**")
            weight_rows = []
            for slot in ("hero", "proof", "cta"):
                for b in active_page["blocks"][slot]:
                    cvr_est = b["alpha"] / (b["alpha"] + b["beta"]) * 100
                    weight_rows.append({
                        "Slot": slot.upper(),
                        "ID": b["id"],
                        "Archetype": b["archetype"],
                        "Est. CVR": f"{cvr_est:.1f}%",
                        "α / β": f"{b['alpha']:.1f} / {b['beta']:.1f}",
                    })
            st.dataframe(pd.DataFrame(weight_rows), use_container_width=True, hide_index=True)

# ==============================================================================
# TAB 2: LOCAL CREATOR-BUSINESS DEAL & PAY-PER-SALE EXCHANGE
# ==============================================================================
with tab_collab:
    if mode_cfg["exchange_focus"] == "business":
        st.subheader("🤝 Post Local Deals & Pay Creators Only on Verified Sales")
        st.caption(
            "Businesses on **Apexmorph Convert** fund escrow deals that creators on **Apexmorph Creator OS** and "
            "**Apexmorph Hype** immediately claim and promote via tracked links & walk-in QR passes."
        )
    else:
        st.subheader("🤝 Claim Local Business Deals & Earn Pay-Per-Sale + Reel Bounties")
        st.caption(
            "Pick an active neighborhood deal funded by a business on **Apexmorph Convert**, share your tracked link "
            "or walk-in QR Deal Pass, and collect instant payouts on every verified sale."
        )

    ex_col1, ex_col2 = st.columns([1.35, 1.05])

    with ex_col1:
        st.markdown("### Active Local Deal Campaigns")
        default_creator_idx = 0 if mode_cfg["key"] == "creator_hype" else 1
        creator_actor = st.selectbox(
            "Creator Wallet View:",
            ["riya_dances_vibe", "arjun_tech_vault", "coach_aria_fit"],
            index=default_creator_idx,
        )

        wallet = exchange.state["creator_wallets"].get(
            creator_actor, {"pending_escrow": 0.0, "earned_total": 0.0}
        )
        w1, w2 = st.columns(2)
        w1.metric(
            f"{creator_actor} · Verified Payouts Earned",
            format_usd_price(wallet["earned_total"], selected_currency, fx_rates, show_usd_ref=selected_currency != "USD"),
        )
        w2.metric(
            "Pending Reel Escrow Bounty",
            format_usd_price(wallet["pending_escrow"], selected_currency, fx_rates, show_usd_ref=selected_currency != "USD"),
        )

        for camp in exchange.state["campaigns"]:
            cid = camp["campaign_id"]
            price_disp = format_usd_price(camp["deal_price"], selected_currency, fx_rates, show_usd_ref=selected_currency != "USD")
            escrow_disp = format_usd_price(camp["escrow_balance"], selected_currency, fx_rates, show_usd_ref=False)
            gmv_disp = format_usd_price(camp["stats"]["gross_gmv"], selected_currency, fx_rates, show_usd_ref=False)
            bounty_disp = format_usd_price(camp["base_bounty"], selected_currency, fx_rates, show_usd_ref=False)
            payout_disp = (
                f"Hybrid ({bounty_disp} Reel Bounty + {camp['commission_pct']:.0f}% Per Sale)"
                if camp.get("base_bounty", 0.0) > 0
                else f"Pay-Per-Sale ({camp['commission_pct']:.0f}% Per Sale)"
            )

            with st.container(border=True):
                top_a, top_b = st.columns([2.2, 1])
                with top_a:
                    st.markdown(f"**{camp['business_name']}** · `{camp['city_zone']}`")
                    st.markdown(f"#### {camp['deal_title']} (`{price_disp}`)")
                    st.caption(
                        f"🏷️ **{camp['discount_badge']}** · 💰 **{payout_disp}** · "
                        f"Escrow Pool: `{escrow_disp}`"
                    )
                with top_b:
                    st.metric(
                        "Verified Sales",
                        f"{camp['stats']['redemptions']} orders",
                        f"{gmv_disp} GMV",
                    )

                is_claimed = creator_actor in camp["claimed_by"]
                if not is_claimed:
                    if st.button(f"⚡ Claim Deal & Generate My QR + Tracked Link", key=f"claim_{cid}"):
                        code = exchange.claim_campaign(cid, creator_actor)
                        st.success(f"Deal claimed! Your walk-in QR code is `{code}`.")
                        st.rerun()
                else:
                    promo_code = camp["promo_codes"].get(creator_actor, "APEX-DEAL")
                    st.info(
                        f"🔗 **Adaptive Deal Link:** `https://deal.apexmorph.app/{cid}?ref={creator_actor}`  \n"
                        f"🎟️ **Walk-In Store QR Pass Code:** `{promo_code}`"
                    )
                    b_col1, b_col2, b_col3 = st.columns(3)
                    with b_col1:
                        if st.button("💳 Simulate Online Checkout", key=f"upi_{cid}", use_container_width=True):
                            res = exchange.record_attributed_sale(cid, creator_actor, "Online Checkout")
                            if res:
                                s_amt = format_usd_price(res["sale_amount"], selected_currency, fx_rates, show_usd_ref=False)
                                c_pay = format_usd_price(res["creator_payout"], selected_currency, fx_rates, show_usd_ref=False)
                                p_fee = format_usd_price(res["platform_fee"], selected_currency, fx_rates, show_usd_ref=False)
                                st.toast(f"Sale {s_amt}! Creator +{c_pay} | Apexmorph +{p_fee}")
                                st.rerun()
                    with b_col2:
                        if st.button("🏪 Simulate In-Store QR Scan", key=f"qr_{cid}", use_container_width=True):
                            res = exchange.record_attributed_sale(cid, creator_actor, f"Store QR ({promo_code})")
                            if res:
                                c_pay = format_usd_price(res["creator_payout"], selected_currency, fx_rates, show_usd_ref=False)
                                b_net = format_usd_price(res["business_net"], selected_currency, fx_rates, show_usd_ref=False)
                                st.toast(f"QR Redeemed! Creator +{c_pay} | Business Net {b_net}")
                                st.rerun()
                    with b_col3:
                        if camp["base_bounty"] > 0:
                            if st.button("🎬 Verify Reel & Release Bounty", key=f"bounty_{cid}", use_container_width=True):
                                out = exchange.release_promo_bounty(
                                    cid, creator_actor, currency=selected_currency, fx_rates=fx_rates
                                )
                                if out["ok"]:
                                    st.toast(out["msg"])
                                else:
                                    st.warning(out["msg"])
                                st.rerun()

    with ex_col2:
        st.markdown("### Publish New Local Business Deal (USD Base)")
        with st.form("new_local_deal_form"):
            b_name = st.text_input("Local Business Name", placeholder="e.g., Velvet Brew Cafe (GK-2)")
            b_zone = st.text_input("Neighborhood / City", placeholder="e.g., Greater Kailash, New Delhi")
            b_niche = st.selectbox("Business Category", ["local.salon", "local.cafe", "ig_seller.skincare", "coach.fitness"])
            d_title = st.text_input("Special Deal / Flash Offer", placeholder="e.g., Flat 30% Off Weekend Brunch for 2")
            d_badge = st.text_input("Promo Badge Copy", placeholder="e.g., Weekend Flash Pass · Limited to 50 Redemptions")

            p1, p2 = st.columns(2)
            with p1:
                d_price_usd = st.number_input("Deal Selling Price (USD $)", min_value=1.0, value=12.0, step=1.0)
                c_pct = st.number_input("Creator Pay-Per-Sale (%)", min_value=5.0, max_value=50.0, value=15.0, step=1.0)
            with p2:
                b_bounty_usd = st.number_input("Fixed Reel Bounty (USD $, optional)", min_value=0.0, value=5.0, step=1.0)
                escrow_amt_usd = st.number_input("Escrow Deposit (USD $)", min_value=10.0, value=100.0, step=10.0)

            if selected_currency != "USD":
                st.caption(
                    f"Converted Preview ({selected_currency}): Deal {format_usd_price(d_price_usd, selected_currency, fx_rates, show_usd_ref=False)} · "
                    f"Bounty {format_usd_price(b_bounty_usd, selected_currency, fx_rates, show_usd_ref=False)} · "
                    f"Escrow {format_usd_price(escrow_amt_usd, selected_currency, fx_rates, show_usd_ref=False)}"
                )

            if st.form_submit_button("🚀 Launch Deal & Open to Local Creators", type="primary"):
                if not b_name.strip() or not d_title.strip():
                    st.error("Enter both the Business Name and Deal Title.")
                else:
                    p_label = (
                        f"Hybrid (${b_bounty_usd:.0f} Reel Bounty + {c_pct:.0f}% Per Sale)"
                        if b_bounty_usd > 0
                        else f"Pay-Per-Sale ({c_pct:.0f}% Per Sale)"
                    )
                    exchange.create_campaign(
                        b_name.strip(),
                        b_niche,
                        b_zone.strip() or "Local Metro",
                        d_title.strip(),
                        d_price_usd,
                        d_badge.strip() or "Special Creator Offer",
                        p_label,
                        b_bounty_usd,
                        c_pct,
                        escrow_amt_usd,
                    )
                    st.success(f"Campaign live for '{b_name.strip()}'! Local creators can now claim and promote it.")
                    st.rerun()

        st.divider()
        st.markdown(f"### Live Split-Payout & Attribution Ledger ({selected_currency})")
        ledger = exchange.state.get("payout_ledger", [])
        if not ledger:
            st.info("Simulate an online checkout or in-store QR scan to see live revenue splits.")
        else:
            formatted_ledger = []
            for row in ledger[:12]:
                item = dict(row)
                for amt_key in ("sale_amount", "creator_payout", "platform_fee", "business_net"):
                    if amt_key in item:
                        item[amt_key] = format_usd_price(
                            float(item[amt_key]), selected_currency, fx_rates, show_usd_ref=False
                        )
                formatted_ledger.append(item)
            st.dataframe(pd.DataFrame(formatted_ledger), use_container_width=True, hide_index=True)

# ==============================================================================
# TAB 3: CREATE NEW CLIENT / CREATOR PAGE (TAILORED TO ACTIVE PRODUCT MODE)
# ==============================================================================
with tab_build:
    st.subheader(f"Deploy a New Page in {selected_mode_label}")
    st.write(
        "Automatically inherits the latest **α / β conversion priors** from the shared Niche Repository "
        "so new pages launch pre-trained on Day 1."
    )

    with st.form("create_page_form"):
        c1, c2 = st.columns(2)
        with c1:
            new_brand = st.text_input("Brand / Creator Name", placeholder="e.g., Kabir Dance Crew")
            new_slug = st.text_input("Subdomain Slug (*.apexmorph.app)", placeholder="e.g., kabirdance")
            new_niche = st.selectbox("Target Niche Repository", mode_cfg["niches"])
        with c2:
            new_offer = st.text_area(
                "Core Offer / Creator Vibe",
                placeholder="e.g., Viral Bollywood dance transitions, custom fan shoutouts & local cafe collabs",
            )
            new_price_usd = st.number_input("Base Price (USD $)", min_value=0.0, value=9.0, step=1.0)
            allow_disc = st.checkbox("Policy Guardrail: Allow Session Perk / Bonus Banner on Hesitation", value=True)

        if selected_currency != "USD":
            st.caption(
                f"Converted Offer Price: {format_usd_price(new_price_usd, selected_currency, fx_rates, show_usd_ref=True)}"
            )

        use_llm = st.checkbox("Use OpenRouter LLM for Custom Primed Reasoning (requires API key in sidebar)", value=False)
        submitted = st.form_submit_button("⚡ Compile Digital World Model & Publish", type="primary")

        if submitted:
            if not new_brand.strip() or not new_slug.strip():
                st.error("Please provide both a Name and a Subdomain Slug.")
            else:
                clean_slug = new_slug.strip().lower().replace(" ", "_")
                priors = repo.get_niche_priors(new_niche)
                price_str = format_usd_price(new_price_usd, selected_currency, fx_rates, show_usd_ref=False)
                if use_llm and api_key.strip():
                    graph = generate_llm_experience_graph(
                        api_key, model_id, clean_slug, new_brand.strip(),
                        new_niche, new_offer.strip() or "Signature Offer",
                        price_str, allow_disc, priors,
                        currency=selected_currency, fx_rates=fx_rates,
                    )
                else:
                    graph = generate_template_experience_graph(
                        clean_slug, new_brand.strip(), new_niche,
                        new_offer.strip() or "Signature Offer",
                        price_str, allow_disc, priors,
                        currency=selected_currency, fx_rates=fx_rates,
                    )
                repo.register_page(graph)
                st.success(
                    f"Published `https://{clean_slug}.apexmorph.app` pre-trained with live `{new_niche}` priors! "
                    "Select it in the left sidebar."
                )

# ==============================================================================
# TAB 4: SHARED NICHE CONVERSION REPOSITORY
# ==============================================================================
with tab_repo:
    st.subheader("Shared Cross-Product Niche Conversion Intelligence Repository")
    st.caption(
        "All three product doorways read and write anonymized structural conversion priors to this single shared brain."
    )

    for n_key, n_data in repo.state["niches"].items():
        with st.expander(f"📂 {n_data['display_name']} (`{n_key}`) — {n_data['total_conversions']}/{n_data['total_impressions']} Pooled Conversions", expanded=True):
            rows = []
            for slot, archs in n_data["archetypes"].items():
                for arch_name, vals in archs.items():
                    win_rate = vals["alpha"] / (vals["alpha"] + vals["beta"]) * 100
                    rows.append({
                        "Block Slot": slot.upper(),
                        "Archetype": arch_name,
                        "Structural Formula": vals["desc"],
                        "Pooled Win Rate": f"{win_rate:.1f}%",
                        "Alpha (Wins)": round(vals["alpha"], 1),
                        "Beta (Misses)": round(vals["beta"], 1),
                    })
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# ==============================================================================
# TAB 5: APEXMORPH CORTEX & OBSERVABILITY AUDIT LOG
# ==============================================================================
with tab_cortex:
    st.subheader("💬 Apexmorph Cortex — Natural-Language Experience Auditor")
    cortex_q = st.text_input(
        "Ask Cortex about your active page, deal exchange, or niche performance:",
        placeholder="e.g., How is individual visitor memory adapting for returning visitors?",
    )
    if st.button("Ask Cortex") and cortex_q.strip():
        niche_info = repo.get_niche_priors(active_page["niche_path"])
        best_hero = max(active_page["blocks"]["hero"], key=lambda x: x["alpha"] / (x["alpha"] + x["beta"]))
        best_cta = max(active_page["blocks"]["cta"], key=lambda x: x["alpha"] / (x["alpha"] + x["beta"]))
        h_rate = best_hero["alpha"] / (best_hero["alpha"] + best_hero["beta"]) * 100
        c_rate = best_cta["alpha"] / (best_cta["alpha"] + best_cta["beta"]) * 100

        st.success(
            f"**Cortex Diagnostic for `{active_page['brand_name']}` (`{active_page['niche_path']}`):**\n\n"
            f"- **Top Performing Hero:** `{best_hero['id']}` (`{best_hero['archetype']}`) at **{h_rate:.1f}%** estimated conversion rate.\n"
            f"- **Top Performing CTA:** `{best_cta['id']}` (`{best_cta['archetype']}`) at **{c_rate:.1f}%** estimated conversion rate.\n"
            f"- **Actionable Recommendation:** Your `{niche_info['display_name']}` repository shows highest conversion from "
            f"**{niche_info['behavioral_rules']['best_converting_traffic']}**. Route traffic with `?intent={best_hero['intent_tags'][0]}` "
            f"or share `?mode=brand_sponsor` when pitching sponsors."
        )

    st.divider()
    st.subheader("Live Observability Stream (Recent Decisions)")
    logs = repo.state.get("observability_log", [])
    if not logs:
        st.info("No visitor sessions logged yet. Simulate visits in Tab 1 to populate the audit stream.")
    else:
        for entry in logs[:15]:
            with st.container(border=True):
                st.markdown(
                    f"**`{entry['timestamp']}`** · Page: `{entry['page_id']}` · Visitor: `{entry.get('visitor', 'anon')}` · "
                    f"Source: `{entry['traffic']}` · **{entry['outcome']}**"
                )
                st.caption(f"Rendered Stack: `{entry['blocks']}`")
                for tr in entry["traces"]:
                    st.write(f"• {tr}")