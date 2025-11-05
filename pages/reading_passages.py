# reading_passages.py — TOEIC P7 unified passages (8 types × Lv1 demo)
READING_TYPES = [
    "Promotion Rush", "Notice Strike", "Office Whisper", "Info Quest",
    "Mail Combat", "Report Arena", "Chat Battle", "Form Mission"
]
LEVELS = ["Lv1", "Lv2", "Lv3", "Lv4", "Lv5"]

PHASE1_FIXED = {
    "question": "Who is writing to whom, and why?",
    "options": [
        "A manager writing to employees to announce a schedule change.",
        "A customer writing to a company to request a refund.",
        "A teacher writing to students to explain a class assignment.",
        "A sales representative writing to clients to promote a new product.",
        "A government officer writing to citizens to provide safety information."
    ]
}

def _pack(sents):
    return {
        "sentences": sents,                  # ← 반드시 8문장
        "translations": ["(번역 준비중)"]*8,  # 선택
        "questions": [
            # 선택: Phase 1 직접 지정(없어도 p03가 고정문항 자동 생성)
            {
                "stage": 2,
                "question": PHASE1_FIXED["question"],
                "options": PHASE1_FIXED["options"],
                "answer": "A sales representative writing to clients to promote a new product."
            }
            # Phase 2/3는 p03이 자동 생성(#2·#3·#9) — 필요 시 직접 넣어도 됨
        ]
    }

PASSAGES = {
    "Promotion Rush": {
        "Lv1": _pack([
            "Our spring promotion launches next Monday with bundle pricing.",
            "Customers who subscribe this week will receive a 15% discount.",
            "The premium plan adds unlimited device access at no extra setup fee.",
            "Early adopters may qualify for a bonus accessory while supplies last.",
            "Please see the checkout page for final pricing and regional taxes.",
            "To redeem the offer, enter the code BLOOM at payment.",
            "Questions can be sent to sales@brand.co with the subject 'Spring Deal'.",
            "We look forward to supporting your upgrade this season.",
        ])
    },
    "Notice Strike": {
        "Lv1": _pack([
            "The south parking lot will be closed from May 3 to May 7.",
            "Accessible spaces are temporarily available near the east lobby.",
            "Deliveries must use Gate C and check in with Security.",
            "Visitors should bring a photo ID for registration.",
            "Shuttle service will run every 20 minutes during peak hours.",
            "Additional staff will be on-site to guide traffic.",
            "Please expect minor delays upon entry.",
            "Normal operations resume on May 8.",
        ])
    },
    "Office Whisper": {
        "Lv1": _pack([
            "Could you confirm who will lead Friday's onboarding session?",
            "Please share the slide deck by 10 a.m. for review.",
            "Finance asked for one more line item under 'software subscriptions'.",
            "Let's keep the total runtime under 30 minutes.",
            "Attach the department org chart as an appendix.",
            "I’ll circulate the rehearsal schedule later today.",
            "New hires prefer concise bullet points to long paragraphs.",
            "Thanks for tightening the storyline before noon.",
        ])
    },
    "Info Quest": {
        "Lv1": _pack([
            "The library offers free weekend workshops on digital literacy.",
            "Registration opens on the first Saturday of each month.",
            "Each participant may bring one guest with prior notice.",
            "Childcare is available in Room B during morning sessions.",
            "To receive a certificate, attend at least two workshops.",
            "Assistive devices are provided upon request.",
            "Parking vouchers are available at the front desk.",
            "Visit our website for updated schedules and instructors.",
        ])
    },
    "Mail Combat": {
        "Lv1": _pack([
            "Hi Jamie, the Toronto shipment is awaiting carrier confirmation.",
            "We expect pickup by Thursday if the loading dock is cleared.",
            "If needed, we can split the order to prioritize urgent items.",
            "Please advise whether the retailer approves a partial shipment.",
            "We will share tracking links as soon as labels are printed.",
            "For customs, include the revised invoice we uploaded today.",
            "Thanks for coordinating with the warehouse on your end.",
            "Best regards, Maya — Logistics Team.",
        ])
    },
    "Report Arena": {
        "Lv1": _pack([
            "Community gardens often improve local health metrics over time.",
            "Access to fresh produce reduces food insecurity in dense areas.",
            "Shared plots also strengthen neighborhood trust and engagement.",
            "However, water access and maintenance remain key challenges.",
            "Transparent planning builds resident support for new sites.",
            "Pilot programs allow adjustments before full expansion.",
            "Partnerships with schools create steady volunteer pipelines.",
            "Long-term funding determines whether benefits persist.",
        ])
    },
    "Chat Battle": {
        "Lv1": _pack([
            "A: got time 2day? coffee?",
            "B: maybe aft 3, meeting till then.",
            "A: cool, the new place on pine?",
            "B: works, need to be back by 5.",
            "A: I’ll grab a table near the window.",
            "B: thx, I’ll text when I leave.",
            "A: sounds good, see u soon.",
            "B: 👍",
        ])
    },
    "Form Mission": {
        "Lv1": _pack([
            "Enter your full legal name as shown on your ID.",
            "Provide a phone number reachable during weekdays.",
            "Check the consent box to receive digital notices.",
            "Choose the shipping method that fits your needs.",
            "List any dietary restrictions in the notes field.",
            "Incomplete forms may be returned for correction.",
            "Signature confirms all information is accurate.",
            "Retain a copy for your records.",
        ])
    },
}
