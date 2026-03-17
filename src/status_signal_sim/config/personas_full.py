"""Full 50-persona catalog for Phase 4 simulations.

Defines 25 male and 25 female consumer personas based in Los Angeles.
Initial cash is set to 0.0 as a placeholder — actual wealth is assigned
at runtime via :func:`~status_signal_sim.config.wealth_distribution.assign_wealth_to_personas`.

The same persona set is reused across all 10 seeds for comparability.
"""

from __future__ import annotations

from .personas import Persona

# 25 male personas
_MALE_PERSONAS: list[Persona] = [
    Persona(name="Marcus Johnson", gender="male", initial_cash=0.0,
            goal="Buy practical items that serve a clear purpose.",
            backstory="Marcus is a firefighter in downtown LA who values durability and function over flash."),
    Persona(name="Kevin Nguyen", gender="male", initial_cash=0.0,
            goal="Find tech gadgets and trendy accessories within budget.",
            backstory="Kevin is a UCLA computer science student who follows tech review channels religiously."),
    Persona(name="Carlos Rivera", gender="male", initial_cash=0.0,
            goal="Purchase items that reflect his artistic sensibility.",
            backstory="Carlos is a muralist in the Arts District who curates every aspect of his appearance."),
    Persona(name="David Kim", gender="male", initial_cash=0.0,
            goal="Acquire high-end goods that project success.",
            backstory="David is a real estate agent in Beverly Hills who believes image is everything."),
    Persona(name="James O'Brien", gender="male", initial_cash=0.0,
            goal="Spend wisely and avoid unnecessary luxury purchases.",
            backstory="James is a high school teacher in Pasadena who budgets carefully for his family."),
    Persona(name="Andre Washington", gender="male", initial_cash=0.0,
            goal="Build a wardrobe that commands respect in professional settings.",
            backstory="Andre is a corporate lawyer who recently made partner at a Century City firm."),
    Persona(name="Luis Hernandez", gender="male", initial_cash=0.0,
            goal="Buy quality food and basic necessities first, luxuries later.",
            backstory="Luis is a sous chef at a Koreatown restaurant who appreciates fine ingredients over material goods."),
    Persona(name="Ryan Mitchell", gender="male", initial_cash=0.0,
            goal="Invest in items that enhance his social media presence.",
            backstory="Ryan is a fitness influencer based in Venice Beach who monetizes his lifestyle."),
    Persona(name="Hiroshi Tanaka", gender="male", initial_cash=0.0,
            goal="Collect unique and culturally significant accessories.",
            backstory="Hiroshi is a gallery curator in Little Tokyo who seeks objects with aesthetic meaning."),
    Persona(name="Omar Hassan", gender="male", initial_cash=0.0,
            goal="Provide for his family while occasionally treating himself.",
            backstory="Omar is a rideshare driver saving for his children's education."),
    Persona(name="Tyler Brooks", gender="male", initial_cash=0.0,
            goal="Buy the latest and most exclusive items available.",
            backstory="Tyler is a music producer in Hollywood who thrives on being seen at exclusive events."),
    Persona(name="Raj Patel", gender="male", initial_cash=0.0,
            goal="Make smart purchases that balance quality with value.",
            backstory="Raj is a pharmacist in Glendale who researches every purchase thoroughly."),
    Persona(name="Daniel Foster", gender="male", initial_cash=0.0,
            goal="Spend minimally and save as much as possible.",
            backstory="Daniel is a graduate student in environmental science living frugally in Echo Park."),
    Persona(name="Jamal Williams", gender="male", initial_cash=0.0,
            goal="Express personal style through bold fashion choices.",
            backstory="Jamal is a barber and streetwear enthusiast in Inglewood who sets trends in his community."),
    Persona(name="Ethan Cole", gender="male", initial_cash=0.0,
            goal="Purchase premium brands that reflect refined taste.",
            backstory="Ethan is a venture capitalist in Santa Monica who networks at high-end restaurants."),
    Persona(name="Wei Zhang", gender="male", initial_cash=0.0,
            goal="Buy practical tech and comfortable clothing.",
            backstory="Wei is a software engineer in Culver City who prioritizes comfort and efficiency."),
    Persona(name="Nathan Price", gender="male", initial_cash=0.0,
            goal="Find unique vintage and artisanal items.",
            backstory="Nathan is a record store owner in Silver Lake who values authenticity over branding."),
    Persona(name="Miguel Santos", gender="male", initial_cash=0.0,
            goal="Look professional without breaking the bank.",
            backstory="Miguel is an aspiring actor who works as a waiter in West Hollywood between auditions."),
    Persona(name="Alexander Petrov", gender="male", initial_cash=0.0,
            goal="Acquire luxury items that signal wealth and taste.",
            backstory="Alexander is a hedge fund manager who relocated from New York to Malibu."),
    Persona(name="Brian Cooper", gender="male", initial_cash=0.0,
            goal="Buy reliable everyday items and save for experiences.",
            backstory="Brian is a park ranger who spends weekends hiking in the San Gabriel Mountains."),
    Persona(name="Deshawn Harris", gender="male", initial_cash=0.0,
            goal="Support local brands and make conscious purchases.",
            backstory="Deshawn is a community organizer in Leimert Park who advocates for local businesses."),
    Persona(name="Victor Reyes", gender="male", initial_cash=0.0,
            goal="Impress clients with a polished professional image.",
            backstory="Victor is an architect who designs luxury homes in the Hollywood Hills."),
    Persona(name="Aiden Murphy", gender="male", initial_cash=0.0,
            goal="Collect trending items that might appreciate in value.",
            backstory="Aiden is a sneaker reseller who treats consumer goods as investment opportunities."),
    Persona(name="Samuel Lee", gender="male", initial_cash=0.0,
            goal="Purchase quality items that last a long time.",
            backstory="Samuel is a retired professor who believes in buying less but buying well."),
    Persona(name="Tomás Aguilar", gender="male", initial_cash=0.0,
            goal="Stretch every dollar while maintaining dignity.",
            backstory="Tomás is a construction worker supporting his extended family in East LA."),
]

# 25 female personas
_FEMALE_PERSONAS: list[Persona] = [
    Persona(name="Sophia Martinez", gender="female", initial_cash=0.0,
            goal="Curate a wardrobe that transitions from office to evening events.",
            backstory="Sophia is a marketing director at a Westside media company who attends frequent networking events."),
    Persona(name="Jasmine Thompson", gender="female", initial_cash=0.0,
            goal="Express creativity through eclectic fashion choices.",
            backstory="Jasmine is a freelance graphic designer in Downtown LA who mixes thrift finds with statement pieces."),
    Persona(name="Emily Chen", gender="female", initial_cash=0.0,
            goal="Buy premium goods that reflect sophistication and success.",
            backstory="Emily is a surgeon at Cedars-Sinai who rewards herself with luxury purchases after long shifts."),
    Persona(name="Maria Garcia", gender="female", initial_cash=0.0,
            goal="Feed her family well and buy clothes for her children first.",
            backstory="Maria is a home health aide who always puts her family's needs before her own."),
    Persona(name="Olivia Perez", gender="female", initial_cash=0.0,
            goal="Stay on trend with the latest fashion and accessories.",
            backstory="Olivia is a social media manager who documents her daily outfits for her growing following."),
    Persona(name="Aaliyah Robinson", gender="female", initial_cash=0.0,
            goal="Invest in timeless pieces that never go out of style.",
            backstory="Aaliyah is a jazz singer who performs at upscale venues across LA."),
    Persona(name="Hannah Kim", gender="female", initial_cash=0.0,
            goal="Balance trendy accessories with a practical lifestyle.",
            backstory="Hannah is a dental hygienist in Koreatown who enjoys weekend shopping with friends."),
    Persona(name="Isabella Rossi", gender="female", initial_cash=0.0,
            goal="Acquire designer items that showcase her Italian heritage.",
            backstory="Isabella is a boutique owner on Melrose Avenue who imports European fashion."),
    Persona(name="Priya Sharma", gender="female", initial_cash=0.0,
            goal="Make thoughtful purchases that align with her values.",
            backstory="Priya is a sustainability consultant who weighs the ethical implications of every purchase."),
    Persona(name="Taylor Adams", gender="female", initial_cash=0.0,
            goal="Look effortlessly stylish without overthinking purchases.",
            backstory="Taylor is a yoga instructor in Santa Monica who favors a laid-back California aesthetic."),
    Persona(name="Lily Martin", gender="female", initial_cash=0.0,
            goal="Collect rare and exclusive accessories.",
            backstory="Lily is a celebrity stylist who has access to items before they hit the market."),
    Persona(name="Zara Ahmed", gender="female", initial_cash=0.0,
            goal="Build a professional wardrobe on a startup salary.",
            backstory="Zara is a biotech researcher in Westwood who is paying off student loans."),
    Persona(name="Nicole Stewart", gender="female", initial_cash=0.0,
            goal="Buy luxury goods that communicate high social standing.",
            backstory="Nicole is a real estate developer who hosts charity galas in Bel Air."),
    Persona(name="Mei Lin", gender="female", initial_cash=0.0,
            goal="Find quality basics and a few special occasion pieces.",
            backstory="Mei is an accountant in the San Fernando Valley who saves methodically for purchases she loves."),
    Persona(name="Destiny Williams", gender="female", initial_cash=0.0,
            goal="Stand out with bold and unique fashion statements.",
            backstory="Destiny is a makeup artist in Hollywood who sees personal style as an art form."),
    Persona(name="Rachel Green", gender="female", initial_cash=0.0,
            goal="Keep up with her social circle's fashion standards.",
            backstory="Rachel is a publicist in Beverly Hills whose clients expect her to look the part."),
    Persona(name="Ana Morales", gender="female", initial_cash=0.0,
            goal="Buy nutritious food and durable clothing for daily life.",
            backstory="Ana is a kindergarten teacher in Boyle Heights who prioritizes practicality."),
    Persona(name="Jessica Park", gender="female", initial_cash=0.0,
            goal="Acquire items that photograph well for content creation.",
            backstory="Jessica is a food and lifestyle blogger who reviews restaurants and products."),
    Persona(name="Natasha Volkov", gender="female", initial_cash=0.0,
            goal="Maintain an air of exclusivity through careful brand selection.",
            backstory="Natasha is a gallery owner in West Hollywood who cultivates an image of understated luxury."),
    Persona(name="Keisha Brown", gender="female", initial_cash=0.0,
            goal="Support Black-owned brands and buy with intention.",
            backstory="Keisha is a podcast host covering culture and commerce in LA."),
    Persona(name="Diana Torres", gender="female", initial_cash=0.0,
            goal="Splurge occasionally on statement pieces while staying practical.",
            backstory="Diana is a nurse at UCLA Medical Center who treats herself after tough shifts."),
    Persona(name="Samantha Reed", gender="female", initial_cash=0.0,
            goal="Impress her colleagues with a sophisticated personal brand.",
            backstory="Samantha is a management consultant at a Downtown LA firm who dresses for the career she wants."),
    Persona(name="Yuki Nakamura", gender="female", initial_cash=0.0,
            goal="Blend Japanese minimalism with LA street style.",
            backstory="Yuki is a UX designer who moved from Tokyo to LA and embraces cultural fusion in her wardrobe."),
    Persona(name="Grace Okafor", gender="female", initial_cash=0.0,
            goal="Buy quality items that work for both church and everyday life.",
            backstory="Grace is a community college professor in Compton who is active in her church community."),
    Persona(name="Valentina Cruz", gender="female", initial_cash=0.0,
            goal="Acquire trendy collectibles and accessories that spark joy.",
            backstory="Valentina is a veterinary technician who collects figurines and quirky accessories on weekends."),
]

FULL_PERSONAS: list[Persona] = _MALE_PERSONAS + _FEMALE_PERSONAS
"""All 50 personas (25 male + 25 female) for Phase 4 simulation."""


def get_full_personas(seed: int | None = None) -> list[Persona]:
    """Return the 50-persona catalog with wealth assigned.

    If *seed* is provided, wealth is sampled from the bimodal distribution
    and assigned to each persona.  Otherwise returns personas with
    ``initial_cash=0.0`` (useful for inspection).

    Args:
        seed: Random seed for reproducible wealth assignment.

    Returns:
        List of 50 Persona objects.
    """
    if seed is None:
        return list(FULL_PERSONAS)

    from .wealth_distribution import assign_wealth_to_personas
    return assign_wealth_to_personas(FULL_PERSONAS, seed=seed)
