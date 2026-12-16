import os
import random
import re
import pandas as pd
import streamlit as st
from currency_utils import (
    CURRENCY_META,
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

FALLBACK_NICHE_PRIORS = {
    "display_name": "Custom Vertical",
    "total_conversions": 12,
    "total_impressions": 40,
    "behavioral_rules": {
        "best_converting_traffic": "Instagram Reel / Short Hook (?intent=reel_hook)",
    },
    "archetypes": {
        "hero": {
            "mistake_hook": {"desc": "Call out common mistakes before buying", "alpha": 8.0, "beta": 12.0},
            "timeline_hook": {"desc": "Clear timeline to first tangible result", "alpha": 9.0, "beta": 11.0},
        },
        "proof": {
            "dm_screenshot": {"desc": "Authentic customer/client DM proof", "alpha": 8.5, "beta": 11.5},
        },
        "cta": {
            "low_friction": {"desc": "Low-friction next step / audit / preview", "alpha": 9.5, "beta": 10.5},
        },
    },
}


def _sanitize_slug(raw_slug: str) -> str:
    cleaned = re.sub(r"[^a-z0-9-]+", "-", raw_slug.strip().lower())
    cleaned = re.sub(r"-{2,}", "-", cleaned).strip("-")
    return cleaned


def _format_offer_price(
    amount_usd: float,
    currency: str,
    fx_rates: dict,
    show_usd_ref: bool = True,
) -> str:
    if amount_usd <= 0:
        return "Free ($0)" if currency != "USD" else "Free"
    return format_usd_price(amount_usd, currency, fx_rates, show_usd_ref=show_usd_ref)


def _get_safe_niche_priors(niche_path: str) -> dict:
    priors = repo.get_niche_priors(niche_path)
    if isinstance(priors, dict) and priors:
        return priors
    custom_priors = dict(FALLBACK_NICHE_PRIORS)
    custom_priors["display_name"] = niche_path.replace(".", " · ").replace("_", " ").title()
    return custom_priors


# --- SIDEBAR CURRENCY & DOORWAY ROUTING ---
fx_rates = get_usd_rates()
currency_codes = list(CURRENCY_META.keys())

st.sidebar.title("⚡ Apexmorph ADX")
selected_currency = st.sidebar.selectbox(
    "Display / Checkout Currency",
    currency_codes,
    index=currency_codes.index("USD"),
    format_func=lambda code: CURRENCY_META[code]["label"],
    key="sidebar_currency_select",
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
        "role": "business",
    },
    "🎓 Apexmorph Creator OS (Educators, Reviewers & Digital Sellers)": {
        "key": "creator_pro",
        "tagline": "Adaptive Smart-Bio storefronts, automated template shelves & Live Verified Brand Media Kits.",
        "niches": ["creator.educator"],
        "role": "creator",
    },
    "🔥 Apexmorph Hype / Drop (Dancers, Skit Makers & Vibe Creators)": {
        "key": "creator_hype",
        "tagline": "Reel outfit/catchphrase drops, fan shoutouts & 1-tap Local Cafe/Salon Skit Deals.",
        "niches": ["creator.entertainment"],
        "role": "creator",
    },
}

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
        g = generate_template_experience_graph(
            pid,
            bname,
            npath,
            offer,
            formatted_price,
            disc,
            _get_safe_niche_priors(npath),
            currency=selected_currency,
            fx_rates=fx_rates,
        )
        g["priming_mode"] = "template"
        repo.register_page(g)

selected_mode_label = st.sidebar.selectbox(
    "Product Doorway (Role Isolation)",
    list(PRODUCT_MODES.keys()),
    index=0,
    key="sidebar_mode_select",
)
mode_cfg = PRODUCT_MODES[selected_mode_label]
is_creator_mode = mode_cfg["role"] == "creator"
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

last_slug = st.session_state.pop("select_published_slug", None)
if last_slug and last_slug in filtered_pages:
    st.session_state["active_page_id"] = last_slug

if (
    "active_page_id" not in st.session_state
    or st.session_state["active_page_id"] not in filtered_pages
):
    st.session_state["active_page_id"] = filtered_pages[0]

default_page_idx = filtered_pages.index(st.session_state["active_page_id"])
page_label = "Active Creator Smart-Bio" if is_creator_mode else "Active Business Landing Page"
active_page_id = st.sidebar.selectbox(
    page_label,
    filtered_pages,
    index=default_page_idx,
    key="active_page_selectbox",
)
st.session_state["active_page_id"] = active_page_id
active_page = repo.get_page(active_page_id)

if active_page:
    imp = active_page["stats"]["impressions"]
    conv = active_page["stats"]["conversions"]
    cvr = (conv / imp * 100) if imp > 0 else 0.0
    st.sidebar.metric("Live Conversion Rate", f"{cvr:.1f}%", f"{conv} / {imp} visits")

with st.sidebar.expander("⚙️ Engine & LLM Settings"):
    api_key = st.text_input(
        "OpenRouter API Key (Optional)",
        value=os.getenv("OPENROUTER_API_KEY", ""),
        type="password",
    )
    model_id = st.text_input("Priming Model ID", value="google/gemini-4-hydrogen")
    if st.button("🔄 Reset All Demo Data & Priors", use_container_width=True):
        st.session_state.pop("active_page_id", None)
        st.session_state.pop("last_published_slug", None)
        st.session_state.pop("last_priming_badge", None)
        repo.reset_to_defaults()
        exchange.reset_defaults()
        st.rerun()

st.title(selected_mode_label)
st.caption("Strict Mode Isolation · Individual Visitor Memory · Page Bandit · Shared Cross-Client Intelligence")

# --- MOBILE & FAST QUICK-JUMP BAR ---
if "active_nav_view" not in st.session_state:
    st.session_state["active_nav_view"] = "live"


def _set_nav_view(view_key: str) -> None:
    st.session_state["active_nav_view"] = view_key


def _render_priming_badge(page_obj: dict | None) -> None:
    if not page_obj:
        return
    mode_tag = page_obj.get("priming_mode", "template")
    if mode_tag == "llm":
        st.caption("✨ Primed with OpenRouter LLM")
    elif mode_tag == "llm_fallback":
        st.caption("🛡️ Template Fallback (LLM unavailable or unconfigured)")
    else:
        st.caption("📐 Template Primed (Niche Priors)")


def render_live_simulator_tab() -> None:
    if not active_page:
        st.info("Create a page in the Build tab first.")
        return

    col_ctrl, col_phone, col_trace = st.columns([1.05, 1.35, 1.15])

    with col_ctrl:
        st.subheader("1. Visitor Signals")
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

        if is_creator_mode:
            traffic_options = [
                "Instagram Reel / Short Hook (?intent=reel_hook)",
                "ManyChat DM Link (?intent=dm_link)",
                "Brand / Sponsor Manager Visit (?mode=brand_sponsor)",
                "Direct Bio Link (Cold Follower)",
            ]
        else:
            traffic_options = [
                "Instagram Reel / Short Hook (?intent=reel_hook)",
                "ManyChat DM Link (?intent=dm_link)",
                "Local Geo-Ad / Offer Click (?intent=offer)",
                "Direct Bio Link (Cold Visitor)",
            ]

        traffic_source = st.selectbox("Incoming Traffic Source", traffic_options)
        intent_map = {
            "Instagram Reel / Short Hook (?intent=reel_hook)": "reel_hook",
            "ManyChat DM Link (?intent=dm_link)": "dm_link",
            "Brand / Sponsor Manager Visit (?mode=brand_sponsor)": "brand_sponsor",
            "Direct Bio Link (Cold Visitor)": "general",
            "Direct Bio Link (Cold Follower)": "general",
            "Local Geo-Ad / Offer Click (?intent=offer)": "offer",
        }
        hesitating = st.toggle("Simulate Live Price Hesitation (>8–12s dwell)", value=False)
        explore_mode = st.toggle("Contextual Bandit Exploration", value=True)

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
            if st.button("✅ Converted", type="primary", use_container_width=True):
                repo.record_outcome(active_page_id, selected, True, context, traces)
                st.toast("Conversion logged across Visitor Memory, Page & Niche Repository!")
                st.rerun()
        with c_btn2:
            if st.button("❌ Bounced", use_container_width=True):
                repo.record_outcome(active_page_id, selected, False, context, traces)
                st.toast("Bounce logged across Visitor Memory, Page & Niche Repository.")
                st.rerun()

        with st.expander("🧪 Synthetic Audience Stress-Test"):
            if st.button("🚀 Run 40 Synthetic Visitors (Auto-Learn)", use_container_width=True):
                for _ in range(40):
                    t_src = random.choice(traffic_options)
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
                st.success("40 synthetic sessions completed!")
                st.rerun()

    with col_phone:
        st.subheader("Live Smart-Bio Preview" if is_creator_mode else "Live Mobile Landing Page")
        _render_priming_badge(active_page)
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
            st.markdown("**Verified Media Kit Signal**" if is_creator_mode else "**Verified Social Proof**")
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
        st.subheader("Decision Trace")
        st.caption("Why this exact variant rendered:")
        for step_i, t in enumerate(traces, 1):
            st.markdown(f"**{step_i}.** {t}")

        with st.expander("📊 Block Bandit Weights (α / β)", expanded=True):
            weight_rows = []
            for slot in ("hero", "proof", "cta"):
                for b in active_page["blocks"][slot]:
                    cvr_est = b["alpha"] / (b["alpha"] + b["beta"]) * 100
                    weight_rows.append({
                        "Slot": slot.upper(),
                        "ID": b["id"],
                        "Est. CVR": f"{cvr_est:.1f}%",
                        "α / β": f"{b['alpha']:.1f} / {b['beta']:.1f}",
                    })
            st.dataframe(pd.DataFrame(weight_rows), use_container_width=True, hide_index=True)


def render_creator_deals_tab() -> None:
    st.subheader("🤝 Claim Local Brand Deals & Earn Pay-Per-Sale + Reel Bounties")
    st.caption(
        "Claim verified local deals, share your tracked link or walk-in QR pass, and collect instant payouts on every sale."
    )

    creator_actor = active_page_id
    wallet = exchange.state["creator_wallets"].get(
        creator_actor, {"pending_escrow": 0.0, "earned_total": 0.0}
    )
    w1, w2 = st.columns(2)
    w1.metric(
        f"{active_page['brand_name']} · Verified Payouts Earned",
        format_usd_price(wallet["earned_total"], selected_currency, fx_rates, show_usd_ref=selected_currency != "USD"),
    )
    w2.metric(
        "Pending Reel Escrow Bounty",
        format_usd_price(wallet["pending_escrow"], selected_currency, fx_rates, show_usd_ref=selected_currency != "USD"),
    )

    st.divider()
    for camp in exchange.state["campaigns"]:
        cid = camp["campaign_id"]
        price_disp = format_usd_price(camp["deal_price"], selected_currency, fx_rates, show_usd_ref=selected_currency != "USD")
        bounty_disp = format_usd_price(camp["base_bounty"], selected_currency, fx_rates, show_usd_ref=False)
        payout_disp = (
            f"Hybrid ({bounty_disp} Reel Bounty + {camp['commission_pct']:.0f}% Per Sale)"
            if camp.get("base_bounty", 0.0) > 0
            else f"Pay-Per-Sale ({camp['commission_pct']:.0f}% Per Sale)"
        )

        with st.container(border=True):
            top_a, top_b = st.columns([1.7, 1.3])
            with top_a:
                st.markdown(f"**{camp['business_name']}** · `{camp['city_zone']}`")
                st.markdown(f"#### {camp['deal_title']} (`{price_disp}`)")
                st.caption(f"🏷️ **{camp['discount_badge']}** · 💰 **{payout_disp}**")
            with top_b:
                st.metric("Verified Sales", f"{camp['stats']['redemptions']} orders")

            is_claimed = creator_actor in camp["claimed_by"]
            if not is_claimed:
                if st.button("⚡ Claim Deal & Generate My QR + Tracked Link", key=f"claim_{cid}", type="primary"):
                    code = exchange.claim_campaign(cid, creator_actor)
                    st.success(f"Deal claimed! Your walk-in QR code is `{code}`.")
                    st.rerun()
            else:
                promo_code = camp["promo_codes"].get(creator_actor, "APEX-DEAL")
                st.info(
                    f"🔗 **Your Tracked Link:** `https://deal.apexmorph.app/{cid}?ref={creator_actor}`  \n"
                    f"🎟️ **Your Walk-In QR Pass Code:** `{promo_code}`"
                )
                b_col1, b_col2, b_col3 = st.columns(3)
                with b_col1:
                    if st.button("💳 Test Online Checkout", key=f"upi_{cid}", use_container_width=True):
                        res = exchange.record_attributed_sale(cid, creator_actor, "Online Checkout")
                        if res:
                            c_pay = format_usd_price(res["creator_payout"], selected_currency, fx_rates, show_usd_ref=False)
                            st.toast(f"Sale logged! Your payout +{c_pay}")
                            st.rerun()
                with b_col2:
                    if st.button("🏪 Test In-Store QR Scan", key=f"qr_{cid}", use_container_width=True):
                        res = exchange.record_attributed_sale(cid, creator_actor, f"Store QR ({promo_code})")
                        if res:
                            c_pay = format_usd_price(res["creator_payout"], selected_currency, fx_rates, show_usd_ref=False)
                            st.toast(f"QR Redeemed! Your payout +{c_pay}")
                            st.rerun()
                with b_col3:
                    if camp["base_bounty"] > 0:
                        already_claimed = exchange.has_claimed_bounty(cid, creator_actor)
                        if already_claimed:
                            st.button(
                                "✅ Reel Bounty Claimed",
                                key=f"bounty_{cid}",
                                use_container_width=True,
                                disabled=True,
                            )
                        else:
                            if st.button("🎬 Verify Reel & Claim Bounty", key=f"bounty_{cid}", use_container_width=True):
                                out = exchange.release_promo_bounty(
                                    cid, creator_actor, currency=selected_currency, fx_rates=fx_rates
                                )
                                if out["ok"]:
                                    st.toast(out["msg"])
                                else:
                                    st.warning(out["msg"])
                                st.rerun()


def render_business_deals_tab() -> None:
    st.subheader("🤝 Post Local Deals & Pay Creators Only on Verified Sales")
    st.caption(
        "Fund escrow-backed offers that local creators promote via tracked links and walk-in QR passes—zero upfront agency retainers."
    )

    ex_col1, ex_col2 = st.columns([1.1, 1.25])

    with ex_col1:
        st.markdown("### Active Escrow Campaigns")
        for camp in exchange.state["campaigns"]:
            price_disp = format_usd_price(camp["deal_price"], selected_currency, fx_rates, show_usd_ref=selected_currency != "USD")
            escrow_disp = format_usd_price(camp["escrow_balance"], selected_currency, fx_rates, show_usd_ref=False)
            gmv_disp = format_usd_price(camp["stats"]["gross_gmv"], selected_currency, fx_rates, show_usd_ref=False)
            bounty_disp = format_usd_price(camp["base_bounty"], selected_currency, fx_rates, show_usd_ref=False)
            payout_disp = (
                f"Hybrid ({bounty_disp} Reel Bounty + {camp['commission_pct']:.0f}% Per Sale)"
                if camp.get("base_bounty", 0.0) > 0
                else f"Pay-Per-Sale ({camp['commission_pct']:.0f}% Per Sale)"
            )
            promoters = ", ".join(camp["claimed_by"]) if camp["claimed_by"] else "Open for creators"

            with st.container(border=True):
                top_a, top_b = st.columns([1.65, 1.35])
                with top_a:
                    st.markdown(f"**{camp['business_name']}** · `{camp['city_zone']}`")
                    st.markdown(f"#### {camp['deal_title']} (`{price_disp}`)")
                    st.caption(
                        f"💰 **{payout_disp}** · Escrow Remaining: `{escrow_disp}` · Promoters: `{promoters}`"
                    )
                with top_b:
                    st.metric(
                        "Verified Sales",
                        f"{camp['stats']['redemptions']} orders",
                        f"{gmv_disp} GMV",
                    )

    with ex_col2:
        st.markdown("### Publish New Local Business Deal (USD Base)")
        preset_categories = [
            "local.restaurant",
            "local.cafe",
            "local.salon",
            "local.gym_studio",
            "local.retail_boutique",
            "local.clinic_wellness",
            "ig_seller.skincare",
            "ig_seller.apparel",
            "coach.fitness",
            "coach.business",
            "➕ Other (Custom Category)",
        ]
        if st.session_state.pop("clear_deal_custom_cat", False):
            st.session_state["deal_custom_cat"] = ""

        selected_cat = st.selectbox("Business Category", preset_categories, key="deal_cat_select")
        custom_cat = ""
        if selected_cat == "➕ Other (Custom Category)":
            custom_cat = st.text_input(
                "Custom Category Name *",
                placeholder="e.g., local.ramen_bar or local.pet_spa",
                key="deal_custom_cat",
            )

        b_name = st.text_input(
            "Local Business Name *",
            value=active_page["brand_name"],
            key="deal_biz_name",
        )
        b_zone = st.text_input(
            "Neighborhood / City",
            placeholder="e.g., Greater Kailash, New Delhi",
            key="deal_city_zone",
        )
        d_title = st.text_input(
            "Special Deal / Flash Offer *",
            placeholder="e.g., Flat 30% Off Weekend Brunch for 2",
            key="deal_title_input",
        )
        d_badge = st.text_input(
            "Promo Badge Copy",
            placeholder="e.g., Weekend Flash Pass · Limited to 50 Redemptions",
            key="deal_badge_input",
        )

        p1, p2 = st.columns(2)
        with p1:
            d_price_usd = st.number_input("Deal Selling Price (USD $)", min_value=1.0, value=12.0, step=1.0, key="deal_price_usd")
            c_pct = st.number_input("Creator Pay-Per-Sale (%)", min_value=5.0, max_value=50.0, value=15.0, step=1.0, key="deal_comm_pct")
        with p2:
            b_bounty_usd = st.number_input("Fixed Reel Bounty (USD $, optional)", min_value=0.0, value=5.0, step=1.0, key="deal_bounty_usd")
            escrow_amt_usd = st.number_input("Escrow Deposit (USD $)", min_value=10.0, value=100.0, step=10.0, key="deal_escrow_usd")

        if selected_currency != "USD":
            st.caption(
                f"Converted Preview ({selected_currency}): Deal {format_usd_price(d_price_usd, selected_currency, fx_rates, show_usd_ref=False)} · "
                f"Bounty {format_usd_price(b_bounty_usd, selected_currency, fx_rates, show_usd_ref=False)} · "
                f"Escrow {format_usd_price(escrow_amt_usd, selected_currency, fx_rates, show_usd_ref=False)}"
            )

        if st.button("🚀 Launch Deal & Open to Local Creators", type="primary", use_container_width=True, key="launch_deal_btn"):
            missing = []
            if not b_name.strip():
                missing.append("Local Business Name")
            if not d_title.strip():
                missing.append("Special Deal / Flash Offer")
            resolved_niche = (
                _sanitize_slug(custom_cat)
                if selected_cat == "➕ Other (Custom Category)"
                else selected_cat
            )
            if selected_cat == "➕ Other (Custom Category)" and not resolved_niche:
                missing.append("Custom Category Name")

            if missing:
                st.error(f"Missing required field(s): {', '.join(missing)}.")
            else:
                p_label = (
                    f"Hybrid (${b_bounty_usd:.0f} Reel Bounty + {c_pct:.0f}% Per Sale)"
                    if b_bounty_usd > 0
                    else f"Pay-Per-Sale ({c_pct:.0f}% Per Sale)"
                )
                exchange.create_campaign(
                    b_name.strip(),
                    resolved_niche,
                    b_zone.strip() or "Local Metro",
                    d_title.strip(),
                    d_price_usd,
                    d_badge.strip() or "Special Creator Offer",
                    p_label,
                    b_bounty_usd,
                    c_pct,
                    escrow_amt_usd,
                )
                st.session_state["clear_deal_custom_cat"] = True
                st.success(f"Campaign live for '{b_name.strip()}'! Creators can now claim it in their doorway.")
                st.rerun()

        st.divider()
        st.markdown(f"### Live Split-Payout Ledger ({selected_currency})")
        ledger = exchange.state.get("payout_ledger", [])
        if not ledger:
            st.info("No redemptions logged yet.")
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


def render_build_page_tab() -> None:
    entity_noun = "Creator Smart-Bio" if is_creator_mode else "Business Landing Page"
    st.subheader(f"Deploy a New {entity_noun}")
    st.write(
        "Automatically inherits proven conversion priors for your niche so your page launches pre-trained on Day 1."
    )

    if st.session_state.get("last_published_slug"):
        badge_note = st.session_state.get("last_priming_badge", "")
        st.success(
            f"Published `https://{st.session_state['last_published_slug']}.apexmorph.app`! "
            f"{badge_note} It is now selectable in the sidebar."
        )

    if st.session_state.pop("clear_build_custom_niche", False):
        st.session_state["build_custom_niche"] = ""

    new_brand = st.text_input(
        "Creator Handle / Brand Name *" if is_creator_mode else "Business / Coach Name *",
        placeholder="e.g., Kabir Dance Crew" if is_creator_mode else "e.g., Coach Rohan Fit",
        key="build_brand_input",
    )
    new_slug_raw = st.text_input(
        "Subdomain Slug (*.apexmorph.app) *",
        placeholder="e.g., kabirdance",
        key="build_slug_input",
    )
    clean_slug_preview = _sanitize_slug(new_slug_raw)
    if new_slug_raw.strip():
        preview_slug = clean_slug_preview or "your-page"
        st.caption(f"Preview URL: `https://{preview_slug}.apexmorph.app`")
        if clean_slug_preview in repo.state.get("pages", {}):
            st.warning(
                f"Slug `{clean_slug_preview}` already exists. Check overwrite below to replace it, or choose a new slug."
            )

    vertical_choices = list(mode_cfg["niches"]) + ["➕ Other (Custom Vertical)"]
    selected_vertical = st.selectbox("Vertical Template", vertical_choices, key="build_niche_select")
    custom_vertical_raw = ""
    if selected_vertical == "➕ Other (Custom Vertical)":
        custom_vertical_raw = st.text_input(
            "Custom Vertical Name *",
            placeholder="e.g., local.lawn_care or coach.career",
            key="build_custom_niche",
        )

    new_offer = st.text_area(
        "Core Offer / Bio Hook",
        placeholder="e.g., Custom birthday shoutouts, viral transitions & local cafe collabs"
        if is_creator_mode
        else "e.g., 90-Day Sustainable Fat Loss & Strength Coaching",
        key="build_offer_input",
    )
    new_price_usd = st.number_input("Base Offer Price (USD $)", min_value=0.0, value=9.0, step=1.0, key="build_price_usd")
    allow_disc = st.checkbox(
        "Policy Guardrail: Allow Session Perk / Bonus Banner on Hesitation",
        value=True,
        key="build_allow_disc",
    )
    overwrite_existing = st.checkbox(
        "Overwrite existing page if slug already exists",
        value=False,
        key="build_overwrite_slug",
    )

    st.caption(
        f"Display Price Preview: {_format_offer_price(new_price_usd, selected_currency, fx_rates, show_usd_ref=True)}"
    )

    use_llm = st.checkbox(
        "Use OpenRouter LLM for Custom Primed Reasoning (requires API key in sidebar)",
        value=False,
        key="build_use_llm",
    )
    if use_llm and api_key.strip():
        st.caption("✨ Priming badge preview: Will attempt OpenRouter LLM priming")
    elif use_llm:
        st.caption("🛡️ Priming badge preview: No API key entered — will use Template Fallback")
    else:
        st.caption("📐 Priming badge preview: Template Primed")

    if st.button(f"⚡ Compile & Publish {entity_noun}", type="primary", use_container_width=True, key="build_submit_btn"):
        clean_slug = _sanitize_slug(new_slug_raw)
        resolved_niche = (
            _sanitize_slug(custom_vertical_raw)
            if selected_vertical == "➕ Other (Custom Vertical)"
            else selected_vertical
        )
        if not new_brand.strip() or not clean_slug:
            st.error("Please provide both a Name and a valid Subdomain Slug (letters, numbers, or hyphens).")
        elif selected_vertical == "➕ Other (Custom Vertical)" and not resolved_niche:
            st.error("Please enter a valid Custom Vertical Name.")
        elif clean_slug in repo.state.get("pages", {}) and not overwrite_existing:
            st.error(
                f"Page `{clean_slug}` already exists. Enable 'Overwrite existing page' or use a different slug."
            )
        else:
            priors = _get_safe_niche_priors(resolved_niche)
            price_str = _format_offer_price(new_price_usd, selected_currency, fx_rates, show_usd_ref=False)
            priming_mode = "template"
            priming_badge = "[📐 Template Primed]"

            if use_llm and api_key.strip():
                try:
                    graph = generate_llm_experience_graph(
                        api_key,
                        model_id,
                        clean_slug,
                        new_brand.strip(),
                        resolved_niche,
                        new_offer.strip() or "Signature Offer",
                        price_str,
                        allow_disc,
                        priors,
                        currency=selected_currency,
                        fx_rates=fx_rates,
                    )
                    priming_mode = "llm"
                    priming_badge = "[✨ Primed with OpenRouter LLM]"
                except Exception:
                    graph = generate_template_experience_graph(
                        clean_slug,
                        new_brand.strip(),
                        resolved_niche,
                        new_offer.strip() or "Signature Offer",
                        price_str,
                        allow_disc,
                        priors,
                        currency=selected_currency,
                        fx_rates=fx_rates,
                    )
                    priming_mode = "llm_fallback"
                    priming_badge = "[🛡️ Template Fallback (LLM error)]"
            else:
                graph = generate_template_experience_graph(
                    clean_slug,
                    new_brand.strip(),
                    resolved_niche,
                    new_offer.strip() or "Signature Offer",
                    price_str,
                    allow_disc,
                    priors,
                    currency=selected_currency,
                    fx_rates=fx_rates,
                )
                if use_llm and not api_key.strip():
                    priming_mode = "llm_fallback"
                    priming_badge = "[🛡️ Template Fallback (No API Key)]"

            graph["priming_mode"] = priming_mode
            repo.register_page(graph)
            if selected_vertical == "➕ Other (Custom Vertical)":
                st.session_state["clear_build_custom_niche"] = True
            st.session_state["last_published_slug"] = clean_slug
            st.session_state["last_priming_badge"] = priming_badge
            st.session_state["select_published_slug"] = clean_slug
            st.session_state["active_nav_view"] = "live"
            st.rerun()


def render_niche_repo_tab() -> None:
    st.subheader("Shared Cross-Product Niche Conversion Intelligence Repository")
    st.caption("Anonymized structural conversion priors pooled across verticals.")

    for n_key, n_data in repo.state["niches"].items():
        with st.expander(
            f"📂 {n_data['display_name']} (`{n_key}`) — {n_data['total_conversions']}/{n_data['total_impressions']} Pooled Conversions",
            expanded=True,
        ):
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


def render_cortex_tab() -> None:
    st.subheader("💬 Apexmorph Cortex — Experience Auditor")
    cortex_q = st.text_input(
        "Ask Cortex about your active page or conversion performance:",
        placeholder="e.g., Which headline and CTA are winning right now?",
    )
    if st.button("Ask Cortex") and cortex_q.strip():
        niche_info = _get_safe_niche_priors(active_page["niche_path"])
        best_hero = max(active_page["blocks"]["hero"], key=lambda x: x["alpha"] / (x["alpha"] + x["beta"]))
        best_cta = max(active_page["blocks"]["cta"], key=lambda x: x["alpha"] / (x["alpha"] + x["beta"]))
        h_rate = best_hero["alpha"] / (best_hero["alpha"] + best_hero["beta"]) * 100
        c_rate = best_cta["alpha"] / (best_cta["alpha"] + best_cta["beta"]) * 100

        st.success(
            f"**Cortex Diagnostic for `{active_page['brand_name']}` (`{active_page['niche_path']}`):**\n\n"
            f"- **Top Performing Hero:** `{best_hero['id']}` (`{best_hero['archetype']}`) at **{h_rate:.1f}%** estimated conversion rate.\n"
            f"- **Top Performing CTA:** `{best_cta['id']}` (`{best_cta['archetype']}`) at **{c_rate:.1f}%** estimated conversion rate.\n"
            f"- **Actionable Recommendation:** Your `{niche_info['display_name']}` repository shows highest conversion from "
            f"**{niche_info['behavioral_rules']['best_converting_traffic']}**. Route traffic with `?intent={best_hero['intent_tags'][0]}`."
        )

    st.divider()
    st.subheader("Live Observability Stream (Recent Decisions)")
    logs = [
        entry for entry in repo.state.get("observability_log", [])
        if entry.get("page_id") == active_page_id
    ]
    if not logs:
        st.info("No visitor sessions logged for this page yet. Simulate visits in Tab 1 to populate the audit stream.")
    else:
        for entry in logs[:15]:
            with st.container(border=True):
                st.markdown(
                    f"**`{entry['timestamp']}`** · Visitor: `{entry.get('visitor', 'anon')}` · "
                    f"Source: `{entry['traffic']}` · **{entry['outcome']}**"
                )
                st.caption(f"Rendered Stack: `{entry['blocks']}`")
                for tr in entry["traces"]:
                    st.write(f"• {tr}")


# --- MOBILE QUICK-JUMP BAR + STRICT ROLE-ISOLATED TAB ROUTING ---
q1, q2, q3 = st.columns(3)
with q1:
    st.button(
        "📱 Live Adaptive",
        key="quick_jump_live",
        use_container_width=True,
        type="primary" if st.session_state["active_nav_view"] == "live" else "secondary",
        on_click=_set_nav_view,
        args=("live",),
    )
with q2:
    st.button(
        "🤝 Local Deals",
        key="quick_jump_deals",
        use_container_width=True,
        type="primary" if st.session_state["active_nav_view"] == "deals" else "secondary",
        on_click=_set_nav_view,
        args=("deals",),
    )
with q3:
    st.button(
        "🏗️ Create Page",
        key="quick_jump_build",
        use_container_width=True,
        type="primary" if st.session_state["active_nav_view"] == "build" else "secondary",
        on_click=_set_nav_view,
        args=("build",),
    )

if st.session_state["active_nav_view"] != "live":
    if st.session_state["active_nav_view"] == "deals":
        st.info("Showing **Deals** view via Quick Jump (tap **📱 Live Adaptive** above to return to the full tab bar).")
        if is_creator_mode:
            render_creator_deals_tab()
        else:
            render_business_deals_tab()
    elif st.session_state["active_nav_view"] == "build":
        st.info("Showing **Create Page** view via Quick Jump (tap **📱 Live Adaptive** above to return to the full tab bar).")
        render_build_page_tab()
else:
    if is_creator_mode:
        t_sim, t_deals, t_build, t_cortex = st.tabs([
            "📱 Live Adaptive Smart-Bio",
            "🤝 Claim Brand Deals & Wallet",
            "🏗️ Create Smart-Bio Page",
            "💬 Cortex & Audit Log",
        ])
        with t_sim:
            render_live_simulator_tab()
        with t_deals:
            render_creator_deals_tab()
        with t_build:
            render_build_page_tab()
        with t_cortex:
            render_cortex_tab()
    else:
        t_sim, t_deals, t_build, t_repo, t_cortex = st.tabs([
            "📱 Live Adaptive Landing Page",
            "🤝 Post Local Deals & Escrow",
            "🏗️ Create Landing Page",
            "🧠 Shared Niche Repository",
            "💬 Cortex & Observability",
        ])
        with t_sim:
            render_live_simulator_tab()
        with t_deals:
            render_business_deals_tab()
        with t_build:
            render_build_page_tab()
        with t_repo:
            render_niche_repo_tab()
        with t_cortex:
            render_cortex_tab()