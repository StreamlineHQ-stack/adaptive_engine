import json
import os
import random
from datetime import datetime
from typing import Dict, List, Any, Optional

EXCHANGE_FILE = "local_collab_state.json"

DEFAULT_CAMPAIGNS: List[Dict[str, Any]] = [
    {
        "campaign_id": "camp_glow_wknd",
        "business_name": "Aura Skin & Hair Studio (Hauz Khas)",
        "niche_path": "local.salon",
        "city_zone": "South Delhi",
        "deal_title": "Weekend Hydra-Glow Facial + Free Scalp Scan",
        "deal_price": 1499.0,
        "discount_badge": "25% OFF Flash Weekend Deal",
        "payout_model": "Hybrid (₹300 Reel Bounty + 15% Per Sale)",
        "base_bounty": 300.0,
        "commission_pct": 15.0,
        "escrow_balance": 12000.0,
        "status": "ACTIVE",
        "claimed_by": ["riya_dances_vibe"],
        "promo_codes": {"riya_dances_vibe": "RIYA-AURA25"},
        "stats": {"clicks": 142, "redemptions": 19, "gross_gmv": 28481.0},
    },
    {
        "campaign_id": "camp_brew_rush",
        "business_name": "Third Wave Corner Cafe & Roastery",
        "niche_path": "local.cafe",
        "city_zone": "Bandra / Koramangala / CyberHub",
        "deal_title": "Buy 1 Get 1 Artisanal Cold Brew + Croissant Combo",
        "deal_price": 450.0,
        "discount_badge": "BOGO Story Swipe-Up Pass",
        "payout_model": "Pay-Per-Sale (20% Per Redeemed QR Pass)",
        "base_bounty": 0.0,
        "commission_pct": 20.0,
        "escrow_balance": 8500.0,
        "status": "ACTIVE",
        "claimed_by": ["riya_dances_vibe", "arjun_tech_vault"],
        "promo_codes": {
            "riya_dances_vibe": "RIYA-BOGO",
            "arjun_tech_vault": "ARJUN-BREW",
        },
        "stats": {"clicks": 265, "redemptions": 41, "gross_gmv": 18450.0},
    },
    {
        "campaign_id": "camp_acne_drop",
        "business_name": "Glowveda Botanicals (IG D2C)",
        "niche_path": "ig_seller.skincare",
        "city_zone": "Pan-India Shipping + COD",
        "deal_title": "21-Day Barrier Repair Starter Kit (3-Step)",
        "deal_price": 1299.0,
        "discount_badge": "₹200 Instant Creator Link Discount",
        "payout_model": "Pay-Per-Sale (18% Per Checkout)",
        "base_bounty": 0.0,
        "commission_pct": 18.0,
        "escrow_balance": 25000.0,
        "status": "ACTIVE",
        "claimed_by": ["arjun_tech_vault"],
        "promo_codes": {"arjun_tech_vault": "ARJUN-GLOW200"},
        "stats": {"clicks": 198, "redemptions": 24, "gross_gmv": 31176.0},
    },
]


class LocalCollabExchange:
    def __init__(self, filepath: str = EXCHANGE_FILE):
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
            "campaigns": json.loads(json.dumps(DEFAULT_CAMPAIGNS)),
            "payout_ledger": [],
            "creator_wallets": {
                "riya_dances_vibe": {"pending_escrow": 300.0, "earned_total": 4871.85},
                "arjun_tech_vault": {"pending_escrow": 0.0, "earned_total": 6212.64},
            },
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
            "campaigns": json.loads(json.dumps(DEFAULT_CAMPAIGNS)),
            "payout_ledger": [],
            "creator_wallets": {
                "riya_dances_vibe": {"pending_escrow": 300.0, "earned_total": 4871.85},
                "arjun_tech_vault": {"pending_escrow": 0.0, "earned_total": 6212.64},
            },
        })

    def create_campaign(
        self,
        business_name: str,
        niche_path: str,
        city_zone: str,
        deal_title: str,
        deal_price: float,
        discount_badge: str,
        payout_model: str,
        base_bounty: float,
        commission_pct: float,
        escrow_deposit: float,
    ) -> Dict[str, Any]:
        cid = f"camp_{random.randint(1000, 9999)}"
        camp = {
            "campaign_id": cid,
            "business_name": business_name,
            "niche_path": niche_path,
            "city_zone": city_zone,
            "deal_title": deal_title,
            "deal_price": float(deal_price),
            "discount_badge": discount_badge,
            "payout_model": payout_model,
            "base_bounty": float(base_bounty),
            "commission_pct": float(commission_pct),
            "escrow_balance": float(escrow_deposit),
            "status": "ACTIVE",
            "claimed_by": [],
            "promo_codes": {},
            "stats": {"clicks": 0, "redemptions": 0, "gross_gmv": 0.0},
        }
        self.state["campaigns"].insert(0, camp)
        self._save()
        return camp

    def claim_campaign(self, campaign_id: str, creator_id: str) -> Optional[str]:
        for camp in self.state["campaigns"]:
            if camp["campaign_id"] == campaign_id:
                if creator_id not in camp["claimed_by"]:
                    camp["claimed_by"].append(creator_id)
                prefix = creator_id.split("_")[0].upper()
                code = f"{prefix}-{random.randint(10, 99)}OFF"
                camp["promo_codes"][creator_id] = code
                if creator_id not in self.state["creator_wallets"]:
                    self.state["creator_wallets"][creator_id] = {
                        "pending_escrow": 0.0,
                        "earned_total": 0.0,
                    }
                if camp["base_bounty"] > 0:
                    self.state["creator_wallets"][creator_id]["pending_escrow"] += camp["base_bounty"]
                self._save()
                return code
        return None

    def release_promo_bounty(self, campaign_id: str, creator_id: str) -> Tuple_or_Dict := Dict[str, Any]:
        for camp in self.state["campaigns"]:
            if camp["campaign_id"] == campaign_id:
                bounty = camp.get("base_bounty", 0.0)
                if bounty <= 0:
                    return {"ok": False, "msg": "This campaign uses pure Pay-Per-Sale (no fixed bounty)."}
                if camp["escrow_balance"] < bounty:
                    return {"ok": False, "msg": "Insufficient campaign escrow balance."}
                camp["escrow_balance"] -= bounty
                wallet = self.state["creator_wallets"].setdefault(
                    creator_id, {"pending_escrow": 0.0, "earned_total": 0.0}
                )
                wallet["pending_escrow"] = max(0.0, wallet["pending_escrow"] - bounty)
                wallet["earned_total"] += bounty
                self.state["payout_ledger"].insert(
                    0,
                    {
                        "timestamp": datetime.now().strftime("%H:%M:%S"),
                        "type": "PROMO BOUNTY RELEASED 🎬",
                        "campaign": camp["business_name"],
                        "creator": creator_id,
                        "sale_amount": 0.0,
                        "creator_payout": round(bounty, 2),
                        "platform_fee": 0.0,
                        "business_net": 0.0,
                        "channel": "Verified Reel + Geo-Tag",
                    },
                )
                self._save()
                return {"ok": True, "msg": f"Released ₹{bounty:.0f} Reel promo bounty to {creator_id}!"}
        return {"ok": False, "msg": "Campaign not found."}

    def record_attributed_sale(
        self,
        campaign_id: str,
        creator_id: str,
        channel: str = "Online UPI Checkout",
        platform_fee_pct: float = 10.0,
    ) -> Optional[Dict[str, Any]]:
        """
        Records a verified online order or in-store QR pass redemption, splits revenue
        between Business, Creator, and Apexmorph, and updates campaign telemetry.
        """
        for camp in self.state["campaigns"]:
            if camp["campaign_id"] == campaign_id:
                sale_amt = float(camp["deal_price"])
                creator_cut = round(sale_amt * (camp["commission_pct"] / 100.0), 2)
                apex_fee = round(sale_amt * (platform_fee_pct / 100.0), 2)
                biz_net = round(sale_amt - creator_cut - apex_fee, 2)

                camp["stats"]["clicks"] += random.randint(2, 6)
                camp["stats"]["redemptions"] += 1
                camp["stats"]["gross_gmv"] = round(camp["stats"]["gross_gmv"] + sale_amt, 2)

                wallet = self.state["creator_wallets"].setdefault(
                    creator_id, {"pending_escrow": 0.0, "earned_total": 0.0}
                )
                wallet["earned_total"] = round(wallet["earned_total"] + creator_cut, 2)

                entry = {
                    "timestamp": datetime.now().strftime("%H:%M:%S"),
                    "type": "PAY-PER-SALE SPLIT 💸",
                    "campaign": camp["business_name"],
                    "creator": creator_id,
                    "sale_amount": sale_amt,
                    "creator_payout": creator_cut,
                    "platform_fee": apex_fee,
                    "business_net": biz_net,
                    "channel": channel,
                }
                self.state["payout_ledger"].insert(0, entry)
                self.state["payout_ledger"] = self.state["payout_ledger"][:50]
                self._save()
                return entry
        return None