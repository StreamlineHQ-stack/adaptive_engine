import pandas as pd
import streamlit as st
from social_events_hub import SocialEventsHub
from local_collab_exchange import LocalCollabExchange


def render_social_and_irl_tab(hub: SocialEventsHub, exchange: LocalCollabExchange) -> None:
    """
    Modular UI renderer for:
    1) Facebook/LinkedIn-style SMB <-> Creator Social Networking & Deal-Forging Wall
    2) Gen Z IRL Local Events, Creator Co-Hosting & Squad QR RSVP Passes
    """
    st.subheader("🌐 Apexmorph Social Collab Wall & Gen Z IRL Local Events")
    st.caption(
        "Unrepresented creators and neighborhood businesses network directly without talent agencies—"
        "forging Pay-Per-Sale deals and packing Gen Z local meetups with live QR pass attribution."
    )

    sub_feed, sub_irl = st.tabs([
        "💬 SMB ↔ Creator Social Wall (Forge Deals in Chat)",
        "🎉 Gen Z IRL Local Events & Squad RSVPs",
    ])

    # ==========================================================================
    # SUB-TAB A: SOCIAL NETWORKING & HANDSHAKE DEAL WALL
    # ==========================================================================
    with sub_feed:
        feed_col, post_col = st.columns([1.45, 1.0])

        with feed_col:
            actor_id = st.selectbox(
                "Browse & Interact As:",
                ["riya_dances_vibe", "arjun_tech_vault", "coach_aria_fit", "aura_studio_hk", "glowveda_skin"],
                key="social_actor_select",
            )

            for post in hub.state["posts"]:
                pid = post["post_id"]
                with st.container(border=True):
                    h1, h2 = st.columns([2.5, 1])
                    with h1:
                        st.markdown(f"**{post['author_name']}** · `{post['badge']}`")
                        st.caption(f"{post['author_role']} · {post['timestamp']} · **{post['post_type']}**")
                    with h2:
                        if post.get("forged_campaign_id"):
                            st.success(f"🤝 Deal Live (`{post['forged_campaign_id']}`)")

                    st.write(post["content"])

                    terms = post["offer_terms"]
                    st.info(
                        f"📋 **Proposed Deal Terms:** `{terms['deal_title']}` (`₹{terms['deal_price']:,.0f}`) · "
                        f"**{terms['commission_pct']:.0f}% Per Sale** + `₹{terms['base_bounty']:.0f}` Bounty · 📍 `{terms['city_zone']}`"
                    )

                    a1, a2 = st.columns([1, 2.2])
                    with a1:
                        if st.button(f"👍 Hype ({post['likes']})", key=f"like_{pid}", use_container_width=True):
                            hub.like_post(pid)
                            st.rerun()
                    with a2:
                        if not post.get("forged_campaign_id"):
                            if st.button(
                                f"🤝 Handshake & Forge Live Deal as {actor_id}",
                                key=f"forge_{pid}",
                                type="primary",
                                use_container_width=True,
                            ):
                                p_label = (
                                    f"Hybrid (₹{terms['base_bounty']:.0f} Bounty + {terms['commission_pct']:.0f}% Per Sale)"
                                    if terms["base_bounty"] > 0
                                    else f"Pay-Per-Sale ({terms['commission_pct']:.0f}% Per Sale)"
                                )
                                new_camp = exchange.create_campaign(
                                    business_name=post["author_name"],
                                    niche_path=terms["niche_path"],
                                    city_zone=terms["city_zone"],
                                    deal_title=terms["deal_title"],
                                    deal_price=terms["deal_price"],
                                    discount_badge="Social Wall Handshake Deal",
                                    payout_model=p_label,
                                    base_bounty=terms["base_bounty"],
                                    commission_pct=terms["commission_pct"],
                                    escrow_deposit=5000.0,
                                )
                                code = exchange.claim_campaign(new_camp["campaign_id"], actor_id)
                                hub.mark_post_forged(pid, new_camp["campaign_id"])
                                st.success(
                                    f"Deal forged! Live in Deal Exchange (`{new_camp['campaign_id']}`) with walk-in QR `{code}`."
                                )
                                st.rerun()

                    # Comments / Pitch Replies
                    if post["comments"]:
                        for c in post["comments"]:
                            st.markdown(f"> 💬 **{c['author']}** ({c['time']}): {c['text']}")

                    c_in1, c_in2 = st.columns([3, 1])
                    with c_in1:
                        reply_txt = st.text_input(
                            "Reply / Pitch",
                            key=f"reply_in_{pid}",
                            placeholder="Drop a pitch or counter-offer...",
                            label_visibility="collapsed",
                        )
                    with c_in2:
                        if st.button("Post Reply", key=f"reply_btn_{pid}", use_container_width=True) and reply_txt.strip():
                            hub.add_comment(pid, actor_id, reply_txt.strip())
                            st.rerun()

        with post_col:
            st.markdown("### Post to the Collab Wall")
            with st.form("create_social_post_form"):
                p_author_name = st.text_input("Your Brand / Creator Display Name", placeholder="e.g., Velvet Brew Cafe")
                p_role = st.text_input("Headline / Neighborhood", placeholder="e.g., Local Specialty Cafe · Bandra West")
                p_type = st.selectbox(
                    "Post Type",
                    ["SMB Collab Drop", "Creator Availability Pitch", "Flash Deal Alert", "Creator Co-Lab Circle"],
                )
                p_body = st.text_area(
                    "Social Post / Pitch",
                    placeholder="e.g., Hosting an acoustic night this Friday—looking for 3 local creators to bring the vibe!",
                )
                p_deal = st.text_input("Attached Offer / Pass Name", placeholder="e.g., Friday Acoustic + Cold Brew Pass")
                c_p1, c_p2 = st.columns(2)
                with c_p1:
                    p_price = st.number_input("Offer Price (₹)", min_value=99.0, value=499.0, step=50.0)
                    p_comm = st.number_input("Per-Sale Commission (%)", min_value=5.0, max_value=50.0, value=18.0)
                with c_p2:
                    p_bounty = st.number_input("Flat Reel Bounty (₹)", min_value=0.0, value=250.0, step=50.0)
                    p_zone = st.text_input("City / Area", value="South Delhi")

                if st.form_submit_button("📣 Publish to Social Wall", type="primary"):
                    if not p_author_name.strip() or not p_body.strip():
                        st.error("Please enter your Display Name and Post text.")
                    else:
                        hub.create_post(
                            author_id=p_author_name.strip().lower().replace(" ", "_"),
                            author_name=p_author_name.strip(),
                            author_role=p_role.strip() or "Apexmorph Member",
                            badge="New Verified Member ✨",
                            post_type=p_type,
                            content=p_body.strip(),
                            deal_title=p_deal.strip() or "Special Collab Offer",
                            deal_price=p_price,
                            commission_pct=p_comm,
                            base_bounty=p_bounty,
                            city_zone=p_zone.strip() or "Local Metro",
                            niche_path="local.cafe",
                        )
                        st.success("Published to the Social Collab Wall!")
                        st.rerun()

    # ==========================================================================
    # SUB-TAB B: GEN Z IRL LOCAL EVENTS & SQUAD RSVP ENGINE
    # ==========================================================================
    with sub_irl:
        ev_col1, ev_col2 = st.columns([1.45, 1.0])

        with ev_col1:
            st.markdown("### Upcoming Gen Z Local Events & Creator Meetups")
            cohost_creator = st.selectbox(
                "Creator Co-Host Account:",
                ["riya_dances_vibe", "arjun_tech_vault", "coach_aria_fit"],
                key="irl_cohost_select",
            )

            for ev in hub.state["events"]:
                eid = ev["event_id"]
                with st.container(border=True):
                    e1, e2 = st.columns([2.2, 1])
                    with e1:
                        st.caption(f"🏷️ **{ev['vibe_tag']}** · 📍 `{ev['city_zone']}` · 🗓️ `{ev['date_time']}`")
                        st.markdown(f"#### {ev['title']}")
                        st.write(f"Hosted by **{ev['host_business']}** · Ticket Pass: `₹{ev['ticket_price']:,.0f}`")
                        st.success(f"🎁 **Gen Z Squad Perk:** {ev['squad_perk']}")
                    with e2:
                        st.metric(
                            "Gen Z RSVPs",
                            f"{ev['rsvp_count']} / {ev['capacity']}",
                            f"₹{ev['gross_ticket_sales']:,.0f} Tickets",
                        )

                    st.caption(f"👥 Going: {', '.join(ev['attendee_names'][:6])}")

                    # Creator Co-Host Link / Join
                    if cohost_creator not in ev["co_hosts"]:
                        if st.button(
                            f"🎤 Co-Host as {cohost_creator} (Earn {ev['creator_commission_pct']:.0f}% Per Ticket)",
                            key=f"cohost_{eid}",
                        ):
                            code = hub.join_as_cohost(eid, cohost_creator)
                            st.success(f"You're an official Co-Host! Share code `{code}`.")
                            st.rerun()
                    else:
                        c_code = ev["co_host_codes"].get(cohost_creator, "APEX-IRL")
                        st.info(
                            f"🎤 **Co-Host Link:** `https://irl.apexmorph.app/{eid}?ref={cohost_creator}` · "
                            f"Squad Promo Code: `{c_code}` ({ev['creator_commission_pct']:.0f}% payout per ticket)"
                        )

                    # Simulate Gen Z Squad RSVP
                    r1, r2, r3 = st.columns([1.4, 1.1, 1.3])
                    with r1:
                        guest_name = st.text_input("Gen Z Guest Name", value="Aarav", key=f"gname_{eid}")
                    with r2:
                        squad_sz = st.selectbox("Squad Size", [1, 2, 3, 4], index=2, key=f"sq_{eid}")
                    with r3:
                        st.write("")
                        if st.button("🎟️ RSVP & Mint QR Pass", key=f"rsvp_{eid}", type="primary", use_container_width=True):
                            active_ref = ev["co_hosts"][0] if ev["co_hosts"] else cohost_creator
                            p_rec = hub.rsvp_genz_squad(eid, guest_name.strip() or "Guest", squad_sz, active_ref)
                            if p_rec:
                                # Also credit the creator wallet in the shared exchange ledger
                                w = exchange.state["creator_wallets"].setdefault(
                                    active_ref, {"pending_escrow": 0.0, "earned_total": 0.0}
                                )
                                w["earned_total"] = round(w["earned_total"] + p_rec["creator_payout"], 2)
                                exchange._save()
                                perk_msg = " + Squad Perk Unlocked! 🎁" if p_rec["squad_perk_unlocked"] else ""
                                st.toast(
                                    f"Pass {p_rec['pass_code']} minted! Creator +{p_rec['creator_payout']:.0f}₹{perk_msg}"
                                )
                                st.rerun()

        with ev_col2:
            st.markdown("### Host a Gen Z IRL Event")
            with st.form("create_irl_event_form"):
                ev_title = st.text_input("Event Title", placeholder="e.g., Sunset Rooftop Open Mic & Thrift Swap")
                ev_host = st.text_input("Venue / Host Name", placeholder="e.g., Social Offline · Saket")
                ev_zone = st.text_input("Neighborhood & City", placeholder="e.g., Saket, New Delhi")
                ev_time = st.text_input("Date & Time", value="Friday · 7:00 PM – 11:00 PM")
                ev_vibe = st.selectbox("Vibe Category", ["Thrift & Music 🎶", "Fitness & Wellness 🏃", "Comedy & Open Mic 🎙️", "Gaming & Anime 🎮"])
                e_c1, e_c2 = st.columns(2)
                with e_c1:
                    ev_price = st.number_input("Entry Pass Price (₹)", min_value=49.0, value=249.0, step=50.0)
                    ev_comm = st.number_input("Creator Co-Host Cut (%)", min_value=10.0, max_value=40.0, value=20.0)
                with e_c2:
                    ev_cap = st.number_input("Venue Capacity", min_value=20, value=100, step=10)
                    ev_perk = st.text_input("Squad Unlock Perk (3+ friends)", value="3+ Friends → Free Welcome Mocktails")

                if st.form_submit_button("🎉 Publish IRL Event & Invite Co-Hosts", type="primary"):
                    if not ev_title.strip() or not ev_host.strip():
                        st.error("Enter both the Event Title and Host Venue.")
                    else:
                        hub.create_event(
                            ev_title.strip(),
                            ev_host.strip(),
                            ev_zone.strip() or "Local Metro",
                            ev_time.strip(),
                            ev_vibe,
                            ev_price,
                            ev_perk.strip(),
                            ev_comm,
                            ev_cap,
                        )
                        st.success("IRL Event published! Local creators can now co-host and drive RSVPs.")
                        st.rerun()

            st.divider()
            st.markdown("### Live Gen Z QR Pass & Co-Host Payout Stream")
            passes = hub.state.get("rsvp_passes", [])
            if not passes:
                st.info("Click '🎟️ RSVP & Mint QR Pass' on any event to see live ticket splits & squad perks.")
            else:
                st.dataframe(pd.DataFrame(passes[:10]), use_container_width=True, hide_index=True)