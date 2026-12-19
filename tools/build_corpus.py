"""Build the bundled training corpus and resource guide for ReflectWell.

Run once:  python tools/build_corpus.py
Outputs:   data/corpus.jsonl, data/resources.json

The corpus holds short, realistic first-person statements that a person
might type when looking for community support. Each statement is labelled
with one resource category. The bundled resource guide below is a SAMPLE
directory that should be replaced with verified local services before any
real-world use.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CORPUS: dict[str, list[str]] = {
    "food_aid": [
        "I can't afford groceries this week and the fridge is almost empty",
        "We ran out of food before payday and need free meals for the kids",
        "Looking for a food bank near me that gives out canned goods and bread",
        "My benefits don't cover enough groceries and we are skipping lunch",
        "Need an emergency food parcel for a family of four",
        "Where can I get free breakfast and dinner during the month?",
        "Fresh produce distribution near our neighborhood, please",
        "I'm unemployed and cannot pay for meals; any food pantry open today",
        "Kids are hungry and there is nothing to eat at home",
        "Need baby formula and cereal from a food aid program",
        "Cooking at home has become too expensive; community kitchen options",
        "We need a food voucher to cover basic groceries this month",
        "Struggling to buy enough rice, beans, and milk for the household",
        "Local soup kitchen or meal delivery for someone unable to shop",
        "We ran out of rice and bread and cannot restock before payday",
        "Food bank opening hours near my neighborhood, please",
        "No money left for groceries; any free meal program this weekend",
        "Single parent stretching benefits to cover enough fruit and dairy",
        "Fresh food pantry or community garden produce available",
        "Need groceries for an elderly neighbor who cannot carry bags",
    ],
    "mental_health": [
        "I feel constantly anxious and overwhelmed and cannot sleep at night",
        "My mood has been very low for weeks and I don't see a way out",
        "Need free counseling or therapy for stress after losing my job",
        "I get panic attacks and want someone to talk to",
        "Burning out from school and work and need mental health support",
        "Going through grief after a loss and need emotional counseling",
        "I feel isolated and lonely; looking for peer support groups",
        "Stress and irritability are hurting my relationships; help available?",
        "Need crisis line because I am having thoughts of self-harm",
        "Depression makes it hard to leave the house; online counseling options",
        "Work anxiety keeps me up; I need affordable therapy and a counselor",
        "A teenager in the family is withdrawn and anxious; youth counseling services",
        "I'm burnt out and need someone to listen without judgment",
        "Want mindfulness or peer group for emotional wellbeing",
        "Constant worry makes it hard to breathe and I need someone to talk to",
        "I've been feeling down and hopeless for weeks; low-cost counseling",
        "Panic attacks at night; looking for therapy that doesn't cost much",
        "Grief after losing a close relative; emotional support group",
        "Burned out studying; student counseling or wellbeing drop-in",
        "Feeling lonely and withdrawn; peer support meeting nearby",
    ],
    "housing_relief": [
        "We are facing eviction and need emergency housing help",
        "Cannot pay rent this month and risk becoming homeless",
        "Looking for a shelter or temporary accommodation for my family",
        "Lease was terminated; where can we stay tonight?",
        "Rising rent is pushing us out; rental assistance programs",
        "Laid off and behind on housing costs; emergency shelter beds",
        "Living in an unsafe place and need help moving to stable housing",
        "Need emergency motel vouchers for a family with young children",
        "Homeless after a breakup and seeking transitional housing",
        "Behind on rent and lease payments; legal aid for eviction relief",
        "Foreclosure worries; affordable housing support nearby",
        "Without a stable address; housing navigation and shelter services",
        "Couch surfing for months; looking for subsidized housing options",
        "Eviction notice received; tenant rights and emergency shelter",
        "Eviction paperwork served; tenant advice and emergency shelter",
        "Can't make rent this month; rental assistance application",
        "Looking for a place to stay tonight after being locked out",
        "Motel voucher needed for a family with small children",
        "Couch surfing with friends; affordable long-term housing help",
        "Lease ended and I need transitional housing options",
    ],
    "elder_care": [
        "My elderly parent needs help with bathing, meals, and daily chores",
        "Grandmother has trouble walking and needs home care services",
        "Looking for a senior day program or respite care for our elder",
        "Dad has memory issues; who provides in-home care for dementia",
        "Elderly relative lives alone; meal delivery and check-in services",
        "Need transportation help for a senior going to medical visits",
        "Mom is frail; assisted living options and caregiver support groups",
        "My grandfather needs help managing medications and appointments",
        "Caregiving for an aging spouse is exhausting; respite care",
        "Senior with limited mobility; home modifications or accessibility aids",
        "Looking for elder abuse protection or welfare checks",
        "Aunt living alone falls often; falls prevention and home care",
        "Need caregiver training for looking after an older relative",
        "Senior isolation; friendly visitor programs for elders",
        "Looking after my father who walks slowly and needs meals delivered",
        "Grandma needs someone to help with washing and dressing each day",
        "Dementia care at home; respite for the main caregiver",
        "Elderly mother alone; daily check-in calls and meal delivery",
        "Senior rides to doctor appointments and pharmacy visits",
        "Caregiver exhaustion; support group and short-term respite stay",
    ],
    "childcare": [
        "I need affordable childcare so I can go back to work",
        "Looking for after-school care for my primary-school kids",
        "Struggling to find daycare for a toddler",
        "Need emergency babysitting for a few days; any childcare subsidies",
        "Preschool slots and early childhood education options nearby",
        "My kids have no care during the summer holidays; camps or clubs",
        "Looking for a licensed childcare center close to home",
        "Need school pickup help and homework supervision for children",
        "Family with infants; breastfeeding-friendly daycare and nursery referral",
        "Unemployed parent seeking free or subsidized nursery placement",
        "Childcare costs consume most of my paycheck; financial aid",
        "Need weekend care for kids while working shifts",
        "Disabled child; specialized inclusive childcare services",
        "Looking for playgroups and early learning groups for young kids",
        "Need daycare for a one-year-old while I attend job interviews",
        "After-school pickup and homework help for two school-age kids",
        "Nursery placement subsidy for a single parent returning to work",
        "Emergency babysitter for a couple of days this week",
        "Playgroup for a toddler and early years learning options",
        "Inclusive care for a child with extra support needs",
    ],
    "utility_relief": [
        "Electricity bill is overdue and I risk having the power cut off",
        "Cannot afford heating costs this winter; energy assistance programs",
        "Water and gas bills are unpaid; emergency utility relief",
        "Need help paying internet bills so my child can attend online class",
        "Rent plus utilities is too high; low-income energy subsidies",
        "Shut-off notice received for electricity; payment plans available",
        "Looking for weatherization or home energy efficiency support",
        "Phone bill unpaid and I need a working line for job applications",
        "Medical device at home runs on power; assistance keeping utilities on",
        "Single parent behind on gas and electric; charity utility grants",
        "Need financial assistance for home cooling during a heat wave",
        "Solar or low-cost appliance programs for low-income households",
        "Utility deposits are unaffordable; connection fee assistance",
        "Prepaid meter credit ran out; emergency top-up support",
        "Heating bill unpaid in winter; energy grant to avoid disconnection",
        "Electricity shut-off notice; payment plan or charity grant",
        "Struggling to pay water and sewer charges this month",
        "Internet bill overdue so my child can attend online lessons",
        "Phone credit ran out; need a working number for job applications",
        "Deposit required to reconnect power; connection assistance",
    ],
}

RESOURCES: dict[str, list[dict]] = {
    "food_aid": [
        {
            "name": "Community Food Pantry (sample listing)",
            "phone": "555-0101",
            "description": "Free groceries, canned goods, bread, and baby formula; check opening hours locally.",
        },
        {
            "name": "Neighborhood Meal Program (sample listing)",
            "phone": "555-0102",
            "description": "Hot breakfast and dinner at the community center; meal delivery for homebound residents.",
        },
    ],
    "mental_health": [
        {
            "name": "Free Counseling Line (sample listing)",
            "phone": "555-0103",
            "description": "Confidential peer support and referrals to low-cost therapy. In immediate danger, call emergency services.",
        },
        {
            "name": "Youth & Family Wellbeing Group (sample listing)",
            "phone": "555-0104",
            "description": "Peer support groups and short-term counseling for students and families.",
        },
    ],
    "housing_relief": [
        {
            "name": "Emergency Shelter Navigation (sample listing)",
            "phone": "555-0105",
            "description": "Shelter beds, motel vouchers, and transitional housing referrals; tenant-rights advice.",
        },
        {
            "name": "Rent Relief Clinic (sample listing)",
            "phone": "555-0106",
            "description": "Help with rent arrears, eviction notices, and affordable housing applications.",
        },
    ],
    "elder_care": [
        {
            "name": "In-Home Senior Care Service (sample listing)",
            "phone": "555-0107",
            "description": "Help with bathing, meals, medication reminders, and companionship for older adults.",
        },
        {
            "name": "Caregiver Respite Program (sample listing)",
            "phone": "555-0108",
            "description": "Short-term relief for caregivers, senior day programs, and mobility-aid referrals.",
        },
    ],
    "childcare": [
        {
            "name": "Subsidized Daycare Directory (sample listing)",
            "phone": "555-0109",
            "description": "Licensed daycare, after-school clubs, and childcare subsidy applications.",
        },
        {
            "name": "Early Learning Playgroup (sample listing)",
            "phone": "555-0110",
            "description": "Playgroups and preschool slots for young children; inclusive placements for disabled kids.",
        },
    ],
    "utility_relief": [
        {
            "name": "Low-Income Energy Assistance (sample listing)",
            "phone": "555-0111",
            "description": "Grants toward heating, electricity, water, and internet bills; shut-off prevention plans.",
        },
        {
            "name": "Utility Deposit & Connection Aid (sample listing)",
            "phone": "555-0112",
            "description": "Help with deposits, prepaid meter top-ups, and low-efficiency appliance replacement programs.",
        },
    ],
}


def main() -> None:
    data_dir = ROOT / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    records = []
    for label, texts in CORPUS.items():
        for text in texts:
            records.append({"text": text, "label": label})

    corpus_path = data_dir / "corpus.jsonl"
    with corpus_path.open("w", encoding="utf-8") as fh:
        for record in records:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")

    resources_path = data_dir / "resources.json"
    resources_path.write_text(
        json.dumps(RESOURCES, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print(f"Wrote {len(records)} corpus records to {corpus_path}")
    print(f"Wrote resource guide with {len(RESOURCES)} categories to {resources_path}")


if __name__ == "__main__":
    main()
