import json
import os
import random
from datetime import datetime
from typing import Dict, List, Any, Optional

SOCIAL_EVENTS_FILE = "social_events_state.json"

DEFAULT_SOCIAL_POSTS: List[Dict[str, Any]] = [
    {
        "post_id": "post_101",
        "author_id": "aura_studio_hk",
        "author_name": "Aura Skin & Hair Studio",
        "author_role": "Local Business · Hauz Khas, Delhi",
        "badge": "Instant Escrow Payer ✅",
        "post_type": "SMB Collab Drop",
        "timestamp": "18 mins ago",
        "content": (
            "Launching our Saturday 'Glass-Skin & Matcha' pop-up in Hauz Khas! Looking for 4 local lifestyle/beauty "
            "creators (2k–30k followers) to drop a quick GRWM Reel. Paying ₹350 flat Reel bounty + 15% per walk-in QR booking."
        ),
        "offer_terms": {
            "deal_title": "Glass-Skin & Matcha Pop-Up Pass",
            "deal_price": 1299.0,
            "commission_pct": 15.0,
            "base_bounty": 350.0,
            "city_zone": "Hauz Khas, South Delhi",
            "niche_path": "local.salon",
        },
        "likes": 19,
        "comments": [
            {
                "author": "riya_dances_vibe",
                "text": "Shooting in SDA Market right next door this Friday! Can do a transition Reel + Story QR sticker.",
                "time": "9 mins ago",
            }
        ],
        "forged_campaign_id": None,
    },
    {
        "post_id": "post_102",
        "author_id": "riya_dances_vibe",
        "author_name": "Riya Dances & Skits",
        "author_role": "Entertainment Creator · 14.2K Followers",
        "badge": "Verified Closer 🔥",
        "post_type": "Creator Availability Pitch",
        "timestamp": "1 hour ago",
        "content": (
            "Filming street-interview comedy skits & dance transitions in Connaught Place & Khan Market this Sunday! "
            "Have 2 open brand/cafe shoutout slots—happy to work on Pay-Per-Sale QR passes if your vibe is fun."
        ),
        "offer_terms": {
            "deal_title": "Sunday CP Viral Skit + Walk-In QR Drop",
            "deal_price": 699.0,
            "commission_pct": 20.0,
            "base_bounty": 250.0,
            "city_zone": "Connaught Place / Khan Market",
            "niche_path": "local.cafe",
        },
        "likes": 34,
        "comments": [],
        "forged_campaign_id": None,
    },
    {
        "post_id": "post_103",
        "author_id": "arjun_tech_vault",
        "author_name": "Arjun AI & Tech",
        "author_role": "Knowledge Creator · 28.5K Followers",
        "badge": "Top Tech Converter ⚡",
        "post_type": "Creator Co-Lab Circle",
        "timestamp": "3 hours ago",
        "content": (
            "Just tested a 'Hook + Inline Micro-Elicit' smart-bio flow from our Niche Repository—jumped from 3.1% to 7.4% CTR! "
            "Any local co-working spaces or gadget cafes in Bangalore/Delhi want to co-host a Sunday AI Builder Meetup?"
        ),
        "offer_terms": {
            "deal_title": "Sunday AI Creators & Builders Espresso Pass",
            "deal_price": 499.0,
            "commission_pct": 18.0,
            "base_bounty": 0.0,
            "city_zone": "Koramangala / South Delhi",
            "niche_path": "local.cafe",
        },
        "likes": 47,
        "comments": [],
        "forged_campaign_id": None,
    },
]

DEFAULT_IRL_EVENTS: List[Dict[str, Any]] = [
    {
        "event_id": "irl_thrift_01",
        "title": "Midnight Thrift, Vinyl & Indie Acoustic Jam",
        "host_business": "Third Wave Corner Cafe & Roastery",
        "city_zone": "Hauz Khas Village, Delhi",
        "date_time": "Saturday · 6:30 PM – 10:30 PM",
        "vibe_tag": "Thrift & Music 🎶",
        "ticket_price": 299.0,
        "squad_perk": "Bring 3 friends → Unlock Free Iced Cold Brews + VIP Front Row",
        "creator_commission_pct": 20.0,
        "co_hosts": ["riya_dances_vibe"],
        "co_host_codes": {"riya_dances_vibe": "RIYA-IRL20"},
        "rsvp_count": 64,
        "capacity": 100,
        "attendee_names": ["Ananya", "Kabir", "Meera", "Dev", "Zoya", "+59 Gen Z squad"],
        "gross_ticket_sales": 19136.0,
    },
    {
        "event_id": "irl_runclub_02",
        "title": "Sunday 5K Sunrise Run Club + Matcha & Mobility",
        "host_business": "Coach Aria Fit × Velvet Brew",
        "city_zone": "Lodhi Garden / Bandra Promenade",
        "date_time": "Sunday · 7:00 AM – 9:30 AM",
        "vibe_tag": "Fitness & Wellness 🏃",
        "ticket_price": 199.0,
        "squad_perk": "Squad of 4 → Free Post-Run Smoothie Bowl & Recovery Tape",
        "creator_commission_pct": 25.0,
        "co_hosts": ["coach_aria_fit", "arjun_tech_vault"],
        "co_host_codes": {
            "coach_aria_fit": "ARIA-RUN25",
            "arjun_tech_vault": "ARJUN-RUN25",
        },
        "rsvp_count": 48,
        "capacity": 80,
        "attendee_names": ["Rohan", "Tara", "Ishaan", "Neha", "+44 Gen Z runners"],
        "gross_ticket_sales": 9552.0,
    },
]


class SocialEventsHub:
    def __init__(self, filepath: str = SOCIAL_EVENTS_FILE):
        self.filepath = filepath
        self.state = self._load()

    def _load(self) -> Dict[str, Any]:
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        initial = {
            "posts": json.loads(json.dumps(DEFAULT_SOCIAL_POSTS)),
            "events": json.loads(json.dumps(DEFAULT_IRL_EVENTS)),
            "rsvp_passes": [],
        }
        self._save(initial)
        return initial

    def _save(self, data: Dict[str, Any] = None) -> None:
        if data is not None:
            self.state = data
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2)

    def reset_defaults(self) -> None:
        self._save({
            "posts": json.loads(json.dumps(DEFAULT_SOCIAL_POSTS)),
            "events": json.loads(json.dumps(DEFAULT_IRL_EVENTS)),
            "rsvp_passes": [],
        })

    # --- SOCIAL FEED METHODS ---
    def create_post(
        self,
        author_id: str,
        author_name: str,
        author_role: str,
        badge: str,
        post_type: str,
        content: str,
        deal_title: str,
        deal_price: float,
        commission_pct: float,
        base_bounty: float,
        city_zone: str,
        niche_path: str,
    ) -> Dict[str, Any]:
        post = {
            "post_id": f"post_{random.randint(1000, 9999)}",
            "author_id": author_id,
            "author_name": author_name,
            "author_role": author_role,
            "badge": badge,
            "post_type": post_type,
            "timestamp": "Just now",
            "content": content,
            "offer_terms": {
                "deal_title": deal_title,
                "deal_price": float(deal_price),
                "commission_pct": float(commission_pct),
                "base_bounty": float(base_bounty),
                "city_zone": city_zone,
                "niche_path": niche_path,
            },
            "likes": 1,
            "comments": [],
            "forged_campaign_id": None,
        }
        self.state["posts"].insert(0, post)
        self._save()
        return post

    def like_post(self, post_id: str) -> None:
        for p in self.state["posts"]:
            if p["post_id"] == post_id:
                p["likes"] += 1
                self._save()
                break

    def add_comment(self, post_id: str, author: str, text: str) -> None:
        for p in self.state["posts"]:
            if p["post_id"] == post_id:
                p["comments"].append({
                    "author": author,
                    "text": text,
                    "time": "Just now",
                })
                self._save()
                break

    def mark_post_forged(self, post_id: str, campaign_id: str) -> None:
        for p in self.state["posts"]:
            if p["post_id"] == post_id:
                p["forged_campaign_id"] = campaign_id
                self._save()
                break

    # --- GEN Z IRL LOCAL EVENTS METHODS ---
    def create_event(
        self,
        title: str,
        host_business: str,
        city_zone: str,
        date_time: str,
        vibe_tag: str,
        ticket_price: float,
        squad_perk: str,
        creator_commission_pct: float,
        capacity: int,
    ) -> Dict[str, Any]:
        ev = {
            "event_id": f"irl_{random.randint(1000, 9999)}",
            "title": title,
            "host_business": host_business,
            "city_zone": city_zone,
            "date_time": date_time,
            "vibe_tag": vibe_tag,
            "ticket_price": float(ticket_price),
            "squad_perk": squad_perk,
            "creator_commission_pct": float(creator_commission_pct),
            "co_hosts": [],
            "co_host_codes": {},
            "rsvp_count": 1,
            "capacity": int(capacity),
            "attendee_names": ["Host Squad"],
            "gross_ticket_sales": 0.0,
        }
        self.state["events"].insert(0, ev)
        self._save()
        return ev

    def join_as_cohost(self, event_id: str, creator_id: str) -> Optional[str]:
        for ev in self.state["events"]:
            if ev["event_id"] == event_id:
                if creator_id not in ev["co_hosts"]:
                    ev["co_hosts"].append(creator_id)
                prefix = creator_id.split("_")[0].upper()
                code = f"{prefix}-IRL{int(ev['creator_commission_pct'])}"
                ev["co_host_codes"][creator_id] = code
                self._save()
                return code
        return None

    def rsvp_genz_squad(
        self,
        event_id: str,
        guest_name: str,
        squad_size: int,
        ref_creator_id: str,
    ) -> Optional[Dict[str, Any]]:
        for ev in self.state["events"]:
            if ev["event_id"] == event_id:
                ev["rsvp_count"] += squad_size
                total_paid = round(ev["ticket_price"] * squad_size, 2)
                ev["gross_ticket_sales"] = round(ev["gross_ticket_sales"] + total_paid, 2)
                tag = f"{guest_name} (+{squad_size - 1} squad)" if squad_size > 1 else guest_name
                ev["attendee_names"].insert(0, tag)

                creator_cut = round(total_paid * (ev["creator_commission_pct"] / 100.0), 2)
                apex_fee = round(total_paid * 0.10, 2)
                host_net = round(total_paid - creator_cut - apex_fee, 2)

                pass_record = {
                    "timestamp": datetime.now().strftime("%H:%M:%S"),
                    "pass_code": f"IRL-{random.randint(10000, 99999)}",
                    "event_title": ev["title"],
                    "guest": tag,
                    "squad_size": squad_size,
                    "ref_creator": ref_creator_id,
                    "total_paid": total_paid,
                    "creator_payout": creator_cut,
                    "apex_fee": apex_fee,
                    "host_net": host_net,
                    "squad_perk_unlocked": squad_size >= 3,
                }
                self.state["rsvp_passes"].insert(0, pass_record)
                self.state["rsvp_passes"] = self.state["rsvp_passes"][:40]
                self._save()
                return pass_record
        return None