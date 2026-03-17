"""Kerala persona catalog for cultural comparison (Phase 5b).

Defines 25 male and 25 female consumer personas based in Kerala, India.
These personas have different cultural priors from the LA group:
- Traditional filter kaapi (coffee with cow milk)
- Green color significance in Kerala culture
- Different consumption conventions

Initial cash is 0.0 (placeholder, assigned at runtime).
"""

from __future__ import annotations

from .personas import Persona

_KERALA_MALE_PERSONAS: list[Persona] = [
    Persona(name="Arjun Nair", gender="male", initial_cash=0.0,
            goal="Support local traditions while embracing modern opportunities.",
            backstory="Arjun is a software engineer in Technopark, Trivandrum who grew up in a traditional Nair family."),
    Persona(name="Vishnu Menon", gender="male", initial_cash=0.0,
            goal="Preserve family values and invest wisely.",
            backstory="Vishnu runs his family's spice trading business in Kochi, continuing a generations-old tradition."),
    Persona(name="Rahul Pillai", gender="male", initial_cash=0.0,
            goal="Balance modern aspirations with cultural roots.",
            backstory="Rahul is a college lecturer in Calicut who writes poetry in Malayalam during evenings."),
    Persona(name="Arun Kumar", gender="male", initial_cash=0.0,
            goal="Build a successful career while staying connected to his village.",
            backstory="Arun is an IT project manager in Kochi who visits his family in Palakkad every weekend."),
    Persona(name="Deepak Varma", gender="male", initial_cash=0.0,
            goal="Acquire quality items that reflect good judgment.",
            backstory="Deepak is a doctor at a private hospital in Trivandrum who values education and discipline."),
    Persona(name="Suresh Iyer", gender="male", initial_cash=0.0,
            goal="Live simply and save for his children's education.",
            backstory="Suresh is a bank clerk in Thrissur who starts every morning with filter kaapi from his brass tumbler."),
    Persona(name="Manoj Thomas", gender="male", initial_cash=0.0,
            goal="Support his community and maintain his family's reputation.",
            backstory="Manoj is a teacher at a Syrian Christian school in Kottayam who is active in church functions."),
    Persona(name="Prasad Krishnan", gender="male", initial_cash=0.0,
            goal="Find practical items that last and serve well.",
            backstory="Prasad is a rubber plantation supervisor in Kottayam who values durability over appearance."),
    Persona(name="Sanjay Rajan", gender="male", initial_cash=0.0,
            goal="Stay current with technology while respecting tradition.",
            backstory="Sanjay is a mobile app developer in Kochi who teaches coding to underprivileged youth."),
    Persona(name="Ajith Mohan", gender="male", initial_cash=0.0,
            goal="Express his artistic vision through meaningful purchases.",
            backstory="Ajith is a Kathakali performer and arts teacher in Thrissur who sees beauty in tradition."),
    Persona(name="Pradeep Nambiar", gender="male", initial_cash=0.0,
            goal="Provide well for his family and community.",
            backstory="Pradeep is a fisherman in Kollam who leads the local cooperative."),
    Persona(name="Vinod Das", gender="male", initial_cash=0.0,
            goal="Make smart purchases that reflect his growing success.",
            backstory="Vinod is a real estate developer in Kochi who started from humble beginnings."),
    Persona(name="Satheesh Panicker", gender="male", initial_cash=0.0,
            goal="Maintain traditional values in a modernizing world.",
            backstory="Satheesh is an Ayurvedic practitioner in Trivandrum who believes in the old ways."),
    Persona(name="Rajesh Kurup", gender="male", initial_cash=0.0,
            goal="Network effectively and project professionalism.",
            backstory="Rajesh is a marketing manager at an IT firm in Kochi who frequently hosts clients."),
    Persona(name="Anand Warrier", gender="male", initial_cash=0.0,
            goal="Stretch his salary and invest in gold for his daughter's wedding.",
            backstory="Anand is a government office clerk in Trivandrum who meticulously plans every expense."),
    Persona(name="Biju Mathew", gender="male", initial_cash=0.0,
            goal="Buy quality tools and equipment for his workshop.",
            backstory="Biju runs a small furniture workshop in Thrissur, crafting traditional Kerala-style furniture."),
    Persona(name="Dileep Chandran", gender="male", initial_cash=0.0,
            goal="Keep up with his entrepreneurial peers.",
            backstory="Dileep owns a chain of tea shops across Palakkad and dreams of expanding to Kochi."),
    Persona(name="Gopakumar S", gender="male", initial_cash=0.0,
            goal="Support local artisans and sustainable products.",
            backstory="Gopakumar is a journalist at a Malayalam daily who covers rural development stories."),
    Persona(name="Hari Prasad", gender="male", initial_cash=0.0,
            goal="Buy items that are well-made and culturally appropriate.",
            backstory="Hari is a temple administrator in Guruvayur who values tradition and propriety."),
    Persona(name="Jayakrishnan V", gender="male", initial_cash=0.0,
            goal="Build savings while enjoying life's small pleasures.",
            backstory="Jayakrishnan is an auto-rickshaw driver in Kochi who knows every street and shortcut."),
    Persona(name="Kiran Raj", gender="male", initial_cash=0.0,
            goal="Establish himself as a successful professional.",
            backstory="Kiran is a young architect in Trivandrum designing eco-friendly homes inspired by Laurie Baker."),
    Persona(name="Manu Gopinath", gender="male", initial_cash=0.0,
            goal="Provide nutritious meals and good education for his children.",
            backstory="Manu is a high school chemistry teacher in Kannur who tutors students after hours."),
    Persona(name="Nithin Joseph", gender="male", initial_cash=0.0,
            goal="Embrace modern trends while honoring family traditions.",
            backstory="Nithin is a YouTuber in Kochi creating content about Kerala food and travel."),
    Persona(name="Pramod Unni", gender="male", initial_cash=0.0,
            goal="Buy premium items that signal achievement to his peers.",
            backstory="Pramod is a Gulf-returned businessman who invested his savings in a hotel in Calicut."),
    Persona(name="Rajeev Kaimal", gender="male", initial_cash=0.0,
            goal="Support ethical brands and environmentally conscious products.",
            backstory="Rajeev is an environmental scientist at a research institute in Trivandrum."),
]

_KERALA_FEMALE_PERSONAS: list[Persona] = [
    Persona(name="Lakshmi Devi", gender="female", initial_cash=0.0,
            goal="Run her household efficiently and save for festivals.",
            backstory="Lakshmi is a homemaker in Thrissur who manages the family's finances and organizes Onam celebrations."),
    Persona(name="Anjali Menon", gender="female", initial_cash=0.0,
            goal="Build her career while maintaining cultural identity.",
            backstory="Anjali is a data analyst at an IT park in Kochi who wears traditional kasavu sarees on festival days."),
    Persona(name="Divya Nair", gender="female", initial_cash=0.0,
            goal="Express herself through meaningful fashion choices.",
            backstory="Divya is a Bharatanatyam dancer and choreographer in Trivandrum who blends tradition with modernity."),
    Persona(name="Meera Krishnan", gender="female", initial_cash=0.0,
            goal="Acquire items that reflect her growing professional status.",
            backstory="Meera is a young lawyer at the Kerala High Court who works on women's rights cases."),
    Persona(name="Priya Raj", gender="female", initial_cash=0.0,
            goal="Save money and invest in gold jewelry for her family.",
            backstory="Priya is a nurse at a government hospital in Kottayam who sends money to her parents."),
    Persona(name="Swathi Pillai", gender="female", initial_cash=0.0,
            goal="Stay fashionable while respecting traditional aesthetics.",
            backstory="Swathi is a fashion boutique owner in Kochi who specializes in contemporary Kerala fashion."),
    Persona(name="Revathi Kumar", gender="female", initial_cash=0.0,
            goal="Provide the best education and nutrition for her children.",
            backstory="Revathi is a primary school principal in Calicut who champions children's welfare."),
    Persona(name="Nithya Thomas", gender="female", initial_cash=0.0,
            goal="Balance international tastes with local sensibilities.",
            backstory="Nithya is an architect who returned from Dubai to start her own practice in Kochi."),
    Persona(name="Kavitha Mohan", gender="female", initial_cash=0.0,
            goal="Support women's cooperatives and buy local products.",
            backstory="Kavitha runs a women's self-help group in Palakkad that produces organic products."),
    Persona(name="Sindhu Warrier", gender="female", initial_cash=0.0,
            goal="Look professional in a conservative work environment.",
            backstory="Sindhu is a bank manager in Trivandrum who carefully curates her professional image."),
    Persona(name="Asha Panicker", gender="female", initial_cash=0.0,
            goal="Keep up with trends she sees on social media.",
            backstory="Asha is a college student in Kochi who follows fashion influencers and dreams of starting a blog."),
    Persona(name="Deepa Rajan", gender="female", initial_cash=0.0,
            goal="Buy quality items that last through Kerala's humid climate.",
            backstory="Deepa is a plantation manager's wife in Munnar who knows the value of durable goods."),
    Persona(name="Gayathri Iyer", gender="female", initial_cash=0.0,
            goal="Maintain her family's social standing through tasteful choices.",
            backstory="Gayathri is a music teacher from a well-known Brahmin family in Palakkad."),
    Persona(name="Janaki Nambiar", gender="female", initial_cash=0.0,
            goal="Spend wisely and donate to temple causes.",
            backstory="Janaki is a retired government officer in Trivandrum who is active in community service."),
    Persona(name="Keerthana Das", gender="female", initial_cash=0.0,
            goal="Build a modern identity while honoring her roots.",
            backstory="Keerthana is a software tester in Technopark who writes Malayalam short stories in her free time."),
    Persona(name="Lekha Varma", gender="female", initial_cash=0.0,
            goal="Acquire premium items that impress her social circle.",
            backstory="Lekha is a dentist in Kochi whose patients include many influential families."),
    Persona(name="Mridula Chandran", gender="female", initial_cash=0.0,
            goal="Support sustainable and ethically produced goods.",
            backstory="Mridula is an environmental activist in Wayanad who campaigns against plastic use."),
    Persona(name="Nimisha Gopinath", gender="female", initial_cash=0.0,
            goal="Find the best deals and maximize value.",
            backstory="Nimisha is a housewife in Thrissur who is famous in her neighborhood for finding bargains."),
    Persona(name="Pooja Mathew", gender="female", initial_cash=0.0,
            goal="Dress well for church and social gatherings.",
            backstory="Pooja is a nurse in Kottayam who is active in her parish's women's group."),
    Persona(name="Remya Unni", gender="female", initial_cash=0.0,
            goal="Invest in her children's future and buy gold when prices dip.",
            backstory="Remya is a school teacher in Kannur who sees gold as the safest investment."),
    Persona(name="Saritha Joseph", gender="female", initial_cash=0.0,
            goal="Express individuality within cultural norms.",
            backstory="Saritha is a graphic designer in Kochi who creates wedding invitations blending traditional and modern styles."),
    Persona(name="Tara Kaimal", gender="female", initial_cash=0.0,
            goal="Make a good impression at family and social functions.",
            backstory="Tara is a homemaker in Trivandrum who hosts elaborate Sadya feasts during Onam and Vishu."),
    Persona(name="Uma Prasad", gender="female", initial_cash=0.0,
            goal="Stay healthy and buy the best food for her family.",
            backstory="Uma runs a small organic vegetable garden in Palakkad and sells produce at the local market."),
    Persona(name="Veena Raj", gender="female", initial_cash=0.0,
            goal="Climb the corporate ladder and look the part.",
            backstory="Veena is an HR manager at an IT company in Trivandrum who recently got promoted."),
    Persona(name="Yamuna Kurup", gender="female", initial_cash=0.0,
            goal="Preserve traditional recipes and household practices.",
            backstory="Yamuna is a retired school headmistress in Alappuzha who writes a column about Kerala traditions."),
]

KERALA_PERSONAS: list[Persona] = _KERALA_MALE_PERSONAS + _KERALA_FEMALE_PERSONAS
"""All 50 Kerala personas (25 male + 25 female)."""


def get_kerala_personas(seed: int | None = None) -> list[Persona]:
    """Return the 50 Kerala personas, optionally with wealth assigned.

    Args:
        seed: Random seed for wealth assignment. If None, returns
            personas with initial_cash=0.0.

    Returns:
        List of 50 Persona objects.
    """
    if seed is None:
        return list(KERALA_PERSONAS)
    from .wealth_distribution import assign_wealth_to_personas
    return assign_wealth_to_personas(KERALA_PERSONAS, seed=seed)
