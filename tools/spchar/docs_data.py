"""Reference / uncertainty documentation data for CHR-001 .. CHR-025.

All entries are grounded in the internal research notes gathered for this project
(Supernatural Wiki / Fandom page text and image contact sheets, the Pilot transcript,
and ASSETS.md). They deliberately separate reference-grounded facts from interpretive
or provisional design decisions.
"""
from __future__ import annotations

FANDOM = "https://supernatural.fandom.com/wiki/"
WIKI = {
    "pilot": ("Pilot (Supernatural Wiki)", FANDOM + "Pilot"),
    "transcript": ("Pilot transcript (Supernatural Wiki)", FANDOM + "Pilot/Transcript"),
    "dean": ("Dean Winchester (Supernatural Wiki)", FANDOM + "Dean_Winchester"),
    "sam": ("Sam Winchester (Supernatural Wiki)", FANDOM + "Sam_Winchester"),
    "john": ("John Winchester (Supernatural Wiki)", FANDOM + "John_Winchester"),
    "mary": ("Mary Winchester (Supernatural Wiki)", FANDOM + "Mary_Winchester"),
    "jess": ("Jessica Moore (Supernatural Wiki)", FANDOM + "Jessica_Moore"),
    "constance": ("Constance Welch (Supernatural Wiki)", FANDOM + "Constance_Welch"),
    "children": ("Constance Welch's son and daughter (Supernatural Wiki)", FANDOM + "Constance_Welch%27s_son_and_daughter"),
    "joseph": ("Joseph Welch (Supernatural Wiki)", FANDOM + "Joseph_Welch"),
    "troy": ("Troy Squire (Supernatural Wiki)", FANDOM + "Troy_Squire"),
    "amy": ("Amy Hein (Supernatural Wiki)", FANDOM + "Amy_Hein"),
    "rachel": ("Rachel (Pilot) (Supernatural Wiki)", FANDOM + "Rachel_(Pilot)"),
    "pierce": ("Pierce (Supernatural Wiki)", FANDOM + "Pierce"),
    "jaffe": ("Jaffe (Supernatural Wiki)", FANDOM + "Jaffe"),
    "hein": ("Deputy Hein (Supernatural Wiki)", FANDOM + "Deputy_Hein"),
    "luis": ("Luis (Pilot) (Supernatural Wiki)", FANDOM + "Luis_(Pilot)"),
    "azazel": ("Azazel (Supernatural Wiki)", FANDOM + "Azazel"),
}

LICENSE_GENERAL = (
    "Supernatural and its characters are the property of Warner Bros. Television and the respective rights holders. "
    "This is an unofficial fan project. Reference pages were consulted for internal development only; no third-party "
    "images, episode frames, textures or downloaded models are bundled or redistributed. All cube geometry and texture "
    "atlases in this folder are original procedural work created for this project."
)

ASSETS = [
    {
        "id": "CHR-001", "title": "Dean Winchester (Adult)", "priority": "E", "role": "Primary playable character",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["dean", "pilot", "transcript"],
        "verified": [
            "Pilot-era adult Dean Winchester: athletic, broad-shouldered male build and a slightly rugged face with a defined jaw.",
            "Short, naturally styled dark-blond / light-brown hair (quiff with sideburns).",
            "Dark-brown leather jacket as a separate open layer with collar geometry, front opening, seams, pockets and cuff bands.",
            "Grey crew-neck tee, blue jeans, brown belt and dark leather boots.",
        ],
        "uncertainties": [
            "Actor likeness is stylised for a cube-only head: the face is a hand-painted 16x16-style texture plus a small 3D nose and ears, not a photorealistic portrait.",
            "Exact stitch / pocket placement on the leather jacket is an artistic interpretation of the Pilot jacket.",
        ],
        "limitations": [
            "Jacket, tee, trousers and boots are separate cube layers, but fine cloth folds exist only in the texture (cube-only format).",
        ],
    },
    {
        "id": "CHR-002", "title": "Sam Winchester (Adult)", "priority": "E", "role": "Important NPC",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["sam", "pilot", "transcript"],
        "verified": [
            "Pilot-era adult Sam Winchester: noticeably taller and slimmer than CHR-001, with a softer, younger face.",
            "Shaggy, shoulder-length brown hair with a parted fringe framing the face; constructed from layered hair cubes.",
            "Casual layered early-season outfit: open dusty-blue overshirt with rolled sleeves and patch pockets over a light grey graphic tee, dark-blue jeans and brown boots.",
            "Deliberately avoids Dean's leather-jacket silhouette.",
        ],
        "uncertainties": [
            "The light chest graphic on the tee is an original abstract motif; the exact Pilot shirt print is not reproduced.",
            "Exact roll height and colour of the overshirt are matched by eye from reviewed Pilot reference images and are stylised.",
        ],
        "limitations": ["Taller silhouette is achieved through body proportions and hair volume within the shared rig conventions."],
    },
    {
        "id": "CHR-003", "title": "John Winchester", "priority": "E", "role": "NPC",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["john", "pilot", "transcript"],
        "verified": [
            "Middle-aged, experienced hunter: strong mature face with weathering, short dark receding hair, solid practical build.",
            "Practical hunting outfit per the brief: dark coat, neutral shirt, dark jeans, practical brown boots and belt, with subtle wear on the coat.",
        ],
        "uncertainties": [
            "John appears only briefly in the Pilot flashback. The long dark-brown duster coat and olive-grey henley are an interpretive extension of the brief's practical hunter outfit rather than a frame-exact Pilot costume.",
            "Face is aged and weathered by painted marks and shading; actor likeness remains stylised.",
        ],
        "limitations": ["The duster is worn open with coat-tail geometry attached to the body group; it does not flare independently."],
    },
    {
        "id": "CHR-004", "title": "Mary Winchester", "priority": "E", "role": "NPC / flashback character",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["mary", "pilot", "transcript"],
        "verified": [
            "Pilot flashback Mary: adult woman, slim build, long wavy light-blond hair falling over the shoulders, natural feminine face.",
            "Light-coloured (cream-white) long, loose nightgown with a round lace neckline, puff sleeves, gathered flowing skirt and bare feet.",
        ],
        "uncertainties": [
            "Lace pattern, gather layout and exact sleeve volume are stylised for cube geometry; the Pilot reference reads as a simple light nightgown.",
        ],
        "limitations": [
            "The skirt is built from layered cube tiers attached to the body group; it follows the torso pivot and has no separate cloth simulation.",
        ],
    },
    {
        "id": "CHR-005", "title": "Dean Winchester (Child, ~4)", "priority": "E", "role": "Flashback character",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["dean", "mary", "pilot", "transcript"],
        "verified": [
            "Young child Dean (about four years old) in the Pilot flashback: clearly childlike proportions with an oversized head, shorter limbs and a distinct younger face.",
            "Short light-brown boy's hair with a soft quiff; rust-orange striped-sleeve tee, blue jeans and white sneakers based on Pilot flashback imagery reviewed for the project.",
        ],
        "uncertainties": [
            "The Pilot flashback shows child Dean only briefly; exact garment colours / stripe count and sneaker design are simplified and should be confirmed against a high-resolution frame if frame-accurate colours are required.",
        ],
        "limitations": ["Child rig reuses the standard six group names with child-scaled pivots; pose offsets behave identically to adults."],
    },
    {
        "id": "CHR-006", "title": "Sam Winchester (Infant)", "priority": "E", "role": "Infant character",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["sam", "mary", "pilot", "transcript"],
        "verified": [
            "Infant Sam in the Pilot flashback: large head relative to a small torso, very short limbs, soft minimal facial features and fine light-brown baby hair.",
            "Pale-blue footed sleep-and-play onesie with envelope neck, snap crotch and a small duck / star motif, fitted to the infant-scale body.",
        ],
        "uncertainties": [
            "The onesie print (duck / star motif) and exact pale-blue shade are stylised readings of the swaddled infant clothing in the flashback.",
        ],
        "limitations": [
            "Legs are a single sleeper-style leg + foot cube per side (no separate boot geometry); the rig keeps the six standard groups but arm/leg sections are simplified for the scale.",
        ],
    },
    {
        "id": "CHR-007", "title": "Jessica Moore", "priority": "E", "role": "NPC",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["jess", "pilot", "transcript"],
        "verified": [
            "Pilot Jessica Moore: young adult woman, slim build, long dark-brown slightly wavy hair with a parted fringe, friendly natural face.",
            "Pilot outfit: cropped light-blue Smurfs graphic tee exposing a bare midriff, very short white shorts and bare feet.",
        ],
        "uncertainties": [
            "The Smurfs tee graphic is an original, simplified block-art reinterpretation made from coloured texels; it is not a copied image.",
        ],
        "limitations": ["Bare feet and midriff are painted texture detail on cube geometry, not sculpted anatomy."],
        "licensing": "The cropped tee carries a simplified, original block-art motif referring to The Smurfs, a trademark of IMPS / Peyo; review trademark restrictions before any public distribution.",
    },
    {
        "id": "CHR-008", "title": "Constance Welch (Human, 1981)", "priority": "E", "role": "NPC / flashback character",
        "variants": ["default"], "research": "Researched - provisional outfit", "provisional": True,
        "sources": ["constance", "pilot", "transcript"],
        "verified": [
            "Constance Welch in living human form (died 1981, age 24): adult woman, long black hair with a softly feathered 1981 blow-dry, natural warm human skin and a normal face with no ghost effects.",
            "Visually distinct from CHR-009: human skin tone, 1981 civilian clothes, no wet hair, torn dress or deathly pallor.",
        ],
        "uncertainties": [
            "PROVISIONAL OUTFIT: the Pilot presents Constance mainly as the Woman in White ghost; a clear full-body reference for her living-human clothing could not be verified. The cream button-front blouse, high-waisted rust-brown trousers and tan low-heeled shoes are a labelled provisional 1981 civilian design.",
        ],
        "limitations": ["Hair is dry and styled rather than wet; supernatural effects are intentionally absent."],
    },
    {
        "id": "CHR-009", "title": "Constance Welch (Woman in White)", "priority": "E", "role": "Supernatural antagonist",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["constance", "pilot", "transcript"],
        "verified": [
            "Woman in White ghost: deathly pale desaturated skin, dark sunken eye sockets, long wet black centre-parted hair hanging past the shoulders.",
            "Torn, low-cut, long white tiered dress with a ragged wet hem, barefoot.",
            "Clearly different silhouette and palette from the living-human CHR-008.",
        ],
        "uncertainties": [
            "Tier heights and the exact tear pattern are stylised for cube geometry; the dress reads as the Pilot's long torn white nightgown/dress.",
        ],
        "limitations": [
            "The fixed loader renders with entityCutout and opaque atlases, so semi-transparency, glow or water drips are not used. Ghostliness is carried only by the pale palette, dark sockets, wet hair strands and ragged hem.",
        ],
    },
    {
        "id": "CHR-010", "title": "Joseph Welch", "priority": "E", "role": "NPC",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["joseph", "pilot", "transcript"],
        "verified": [
            "Joseph Welch (Constance's husband, Steve Railsback in the Pilot): older adult civilian man with short greying hair and a receding hairline.",
            "Outfit from reviewed Pilot references: unbuttoned tan knit cardigan over a pale blue-grey collared shirt, brown slacks and dark-brown loafers.",
        ],
        "uncertainties": [
            "Knit texture, cardigan ribbing and exact shirt collar shape are artistic simplifications of the live-action costume.",
        ],
        "limitations": ["Cardigan is an open outer layer with painted buttons; it does not hang separately from the torso."],
    },
    {
        "id": "CHR-011", "title": "Troy Squire", "priority": "E", "role": "NPC",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["troy", "pilot", "transcript"],
        "verified": [
            "Troy Squire (Ross Kohn in the Pilot): young adult male, short dark-brown hair with gentle top texture, natural face.",
            "Outfit from reviewed Pilot references: dark navy casual jacket worn open over a deep red / maroon shirt, blue jeans and dark casual sneakers.",
        ],
        "uncertainties": [
            "Jacket cut and sneaker styling are simplified; exact Pilot garment branding is intentionally not reproduced.",
        ],
        "limitations": ["None beyond cube-only stylisation."],
    },
    {
        "id": "CHR-012", "title": "Amy Hein", "priority": "E", "role": "NPC",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["amy", "troy", "pilot", "transcript"],
        "verified": [
            "Amy Hein (Elizabeth Bond in the Pilot): young adult woman, long light-brown hair with a soft side part; daughter of Deputy Hein and girlfriend of Troy Squire.",
            "Outfit from reviewed Pilot references: long-sleeve plum top, blue jeans and light sneakers.",
            "Plot-relevant pentagram-in-circle pendant on a chain, represented as small cube geometry on the chest.",
        ],
        "uncertainties": [
            "The pendant is a blocky approximation of the prop seen in the diner scene; chain links are painted/cube-simplified.",
        ],
        "limitations": [
            "Pendant hangs from the body/torso group (not the head group); extreme head pitch could visually overlap it. It follows the body pivot.",
        ],
    },
    {
        "id": "CHR-013", "title": "Rachel (Amy's Friend)", "priority": "E", "role": "NPC",
        "variants": ["default"], "research": "Researched - identity verified, outfit provisional", "provisional": True,
        "sources": ["rachel", "amy", "pilot", "transcript"],
        "verified": [
            "Identity verified: Rachel (Miriam Korn in the Pilot) is Amy Hein's friend who sits with Amy in the diner and explains the Woman in White legend to Sam and Dean. She is not a different recurring character of the same name.",
        ],
        "uncertainties": [
            "PROVISIONAL OUTFIT: a reliable full-body clothing reference could not be verified from the available Pilot material. The open teal zip hoodie, white tee, khaki trousers, light sneakers and long wavy reddish-brown hair are a clearly labelled provisional early-2000s civilian design.",
        ],
        "limitations": ["Distinct face, hairstyle and palette from CHR-012 (Amy) so the two friends remain easy to tell apart."],
    },
    {
        "id": "CHR-014", "title": "Sheriff Pierce", "priority": "E", "role": "Law enforcement NPC",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["pierce", "jaffe", "pilot", "transcript"],
        "verified": [
            "Sheriff J. Pierce of Jericho (R.D. Call in the Pilot): older adult male with grey-brown hair and a wide grey-brown moustache; heavier build.",
            "Tan sheriff's uniform shirt with epaulets, gold star badge, nameplate and shoulder details, dark-brown trousers, black duty belt with holster/radio/cuffs and brown boots (short-sleeve uniform, no hat).",
        ],
        "uncertainties": [
            "The badge is a generic gold star and the nameplate is an abstract bar; no real-world department insignia is reproduced.",
            "Exact duty-belt pouch order and boot shade are stylistic choices.",
        ],
        "limitations": ["Moustache is painted on the face and echoed as a painted mark on the upper shirt front for readability at game distance."],
    },
    {
        "id": "CHR-015", "title": "Deputy Jaffe", "priority": "E", "role": "Law enforcement NPC",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["jaffe", "pierce", "pilot", "transcript"],
        "verified": [
            "Deputy Jaffe (Derek Webster in the Pilot): Black adult male with very short cropped / faded black hair and a trimmed goatee; different face, skin tone and build from CHR-014.",
            "Tan sheriff's deputy uniform shirt (short sleeves) with epaulets, gold star badge and nameplate, dark charcoal trousers, black duty belt with holster/radio/cuffs and black boots.",
        ],
        "uncertainties": [
            "Generic gold star badge and abstract nameplate; exact uniform tailoring is simplified.",
        ],
        "limitations": ["Shares uniform construction with CHR-014 / CHR-016 but has its own face, hair, body metrics and texture atlas."],
    },
    {
        "id": "CHR-016", "title": "Deputy Hein", "priority": "E", "role": "Law enforcement NPC",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["hein", "amy", "pilot", "transcript"],
        "verified": [
            "Deputy Hein (Robert Peters in the Pilot), Amy Hein's father: older, heavier white male with short brown-grey hair, slightly fuller on top.",
            "Long-sleeve tan sheriff's deputy uniform shirt with epaulets, gold star badge and nameplate, dark brown-grey trousers, duty belt with holster/radio/cuffs and brown boots.",
        ],
        "uncertainties": [
            "Generic gold star badge and abstract nameplate; belt equipment layout is stylised.",
        ],
        "limitations": ["Shares uniform construction with CHR-014 / CHR-015 but has a unique face, hair, heavier body and texture atlas."],
    },
    {
        "id": "CHR-017", "title": "Luis (Ghoul Costume)", "priority": "E", "role": "NPC",
        "variants": ["default"], "research": "Researched - costume type verified, garment details provisional", "provisional": True,
        "sources": ["luis", "pilot", "transcript"],
        "verified": [
            "Identity verified: Luis (Jamil Walker Smith in the Pilot) is Sam and Jessica's friend at Stanford University, seen celebrating with Jess at the Halloween party.",
            "Costume type verified: Luis is dressed as a zombie (Fandom), matching the 'ghoul costume' wording in the brief.",
        ],
        "uncertainties": [
            "PROVISIONAL GARMENT DETAILS: available references confirm the zombie / ghoul costume but not the exact garment cut. Green-grey makeup skin, dark sunken sockets, messy spiked dark hair, a ragged dark-brown torn jacket over a dirty off-white torn tee, ragged dark trousers and worn dark shoes are a clearly labelled provisional costume design.",
        ],
        "limitations": ["Costume damage is painted on intact cube geometry (ragged hems are suggested by the alpha-opaque texture, not transparent holes)."],
    },
    {
        "id": "CHR-018", "title": "The Demon (Azazel, Human Host)", "priority": "E", "role": "Supernatural entity",
        "variants": ["default"], "research": "Researched", "provisional": False,
        "sources": ["azazel", "pilot", "transcript"],
        "verified": [
            "Representation grounded in the Pilot: Azazel appears in a possessed human host (Azazel's First Vessel, played by Kaare Anderson). The model is therefore a human-proportioned possessed host, not a monster.",
            "Supernatural markers restricted to the reference-supported yellow eyes with dark bruised sockets and a pale, unsettling face.",
            "No horns, wings, tail or fantasy armour are added.",
        ],
        "uncertainties": [
            "The host's exact Pilot wardrobe is not fully established in available references; the charcoal-black leather jacket over a black shirt, dark trousers and black dress shoes are an interpretive dark presentation for the possessed host.",
        ],
        "limitations": ["Yellow eye glow is painted, not emissive; the fixed loader has no emissive pass."],
    },
    {
        "id": "CHR-019", "title": "Constance's Two Ghost Children", "priority": "E", "role": "Supernatural child characters",
        "variants": ["child_a", "child_b"], "research": "Researched - garments interpretive", "provisional": False,
        "sources": ["children", "constance", "pilot", "transcript"],
        "verified": [
            "Two unnamed ghost children of Constance and Joseph Welch: a son and a daughter (aged 5 and 6 per the Supernatural Wiki), who appear as pale child spirits in 1981 clothing.",
            "child_a (boy): short dark side-parted hair, young boy's face, pale button-front knee-length nightshirt with striped weave, chest pocket and small buttons over dark trousers, barefoot.",
            "child_b (girl): very long centre-parted dark hair with pale pink side ribbons / pigtails, distinct girl's face, high-neck pale-blue and white lace nightgown with ruffle collar, empire ribbon sash and a two-tier floor-length gathered skirt, barefoot.",
            "Both variants use genuine child proportions (child_a head_top 22.6 px, child_b 21.3 px) rather than scaled adult meshes, and have separate textures and distinct silhouettes.",
        ],
        "uncertainties": [
            "The Pilot shows the children only briefly as ghosts; the specific nightclothes above are interpretive 1981 period designs consistent with the brief and shared appearance notes.",
        ],
        "limitations": [
            "Ghostliness is carried by a pale, slightly cool painted skin palette and muted clothing; transparency/glow is not possible with the fixed loader.",
            "child_b's floor-length skirt is attached to the body group; leg movement is hidden by the skirt tier at rest and may intersect it in extreme poses.",
        ],
    },
    {
        "id": "CHR-020", "title": "Firefighter", "priority": "E", "role": "Background emergency personnel",
        "variants": ["default"], "research": "Researched - generic emergency role", "provisional": False,
        "sources": ["pilot", "transcript"],
        "verified": [
            "Generic background firefighter consistent with the Pilot's emergency-services presence: adult male proportions, protective turnout coat and trousers, helmet, gloves, heavy boots and reflective striping.",
            "Tan / ochre turnout coat and trousers with triple yellow-silver reflective bands, a coat-tail skirt, black leather-style helmet with long rear brim and gold shield, dark gloves, heavy black boots, chest radio and arm radio band.",
        ],
        "uncertainties": [
            "The Pilot does not single out a named firefighter; the face and turnout colours are an original generic design typical of early-2000s US fire departments.",
            "The helmet dome is built from cubes (dome + top + ridge) and reads slightly shallow from some angles; the chest radio is a simplified three-cube prop.",
        ],
        "limitations": ["No breathing apparatus is modelled; the model is a reusable background firefighter with colour-variation-friendly base textures."],
    },
    {
        "id": "CHR-021", "title": "Police Officer", "priority": "E", "role": "Background law enforcement",
        "variants": ["default"], "research": "Researched - generic emergency role", "provisional": False,
        "sources": ["pilot", "transcript", "pierce"],
        "verified": [
            "Generic background police officer consistent with the Pilot's Jericho police presence: adult male proportions, professional uniform, caps and utility belt.",
            "Light-blue uniform shirt with navy epaulets, silver shield badge and nameplate, navy tie area, navy trousers, navy peaked cap with gold badge, black duty belt with holster/radio/cuffs and black boots.",
        ],
        "uncertainties": [
            "Not a specific named Pilot character; the face, hair and uniform colour scheme are an original generic design that avoids duplicating CHR-014..CHR-016.",
            "Badge and cap badge are generic symbols, not real-world department insignia.",
        ],
        "limitations": ["Cap geometry is attached to the head group and follows head rotation."],
    },
    {
        "id": "CHR-022", "title": "Paramedic", "priority": "E", "role": "Background emergency personnel",
        "variants": ["default"], "research": "Researched - generic emergency role", "provisional": False,
        "sources": ["pilot", "transcript"],
        "verified": [
            "Generic background paramedic consistent with the Pilot's emergency-services presence: adult male proportions, practical neat hair, neutral face, EMS uniform and utility gear.",
            "Navy / royal-blue EMS jacket with silver-white reflective stripes, blue Star-of-Life chest patch and back emblem, navy cargo trousers, black boots, utility belt with radio / pouches / flashlight and dark gloves.",
        ],
        "uncertainties": [
            "Generic background role, not a named Pilot character; face and palette are original.",
            "The chest Star-of-Life patch is small and reads blocky at 256 px; the belt flashlight is a simplified two-part cube prop.",
        ],
        "limitations": ["No medical bags or stretchers are included; the model is a reusable background paramedic."],
    },
    {
        "id": "CHR-023", "title": "Neighbours and Residents (4 variants)", "priority": "S1", "role": "Background civilians",
        "variants": ["male_01", "female_01", "male_02", "female_02"],
        "research": "Researched - generic civilian collection", "provisional": False,
        "sources": ["pilot"],
        "verified": [
            "Brief-mandated reusable civilian collection of four independent adults (two male, two female) in ordinary early-2000s clothing; these are background residents, not named primary characters.",
            "male_01: older man, short brown-grey side-combed hair, brown moustache, beige-brown zip-up casual jacket over a green tee, khaki trousers and brown shoes.",
            "female_01: woman, auburn bob curled under at the jaw, cream knit cardigan worn open over a rose-pink blouse, navy trousers and dark flats.",
            "male_02: young man, short black hair styled up in soft spikes, blue zip hoodie over a white tee, dark jeans and grey/white sneakers.",
            "female_02: young woman, blonde hair in a high ponytail, denim jacket worn open over a lavender top, dark jeans and brown ankle boots.",
        ],
        "uncertainties": [
            "These four are original background designs created to the brief, not likenesses of specific named Pilot residents; early-2000s styling is applied interpretively.",
        ],
        "limitations": ["Each variant has its own face, hair, body metrics, palette and texture atlas; no two variants share a texture."],
    },
    {
        "id": "CHR-024", "title": "Wetsuit Divers (2 variants)", "priority": "E", "role": "Background characters",
        "variants": ["diver_a", "diver_b"], "research": "Researched - gear details interpretive", "provisional": False,
        "sources": ["jaffe", "pilot", "transcript"],
        "verified": [
            "Pilot context verified: two (male) sheriff's divers are asked to inspect the river at Sylvania Bridge during the Troy Squire investigation.",
            "Both variants are adult men in full-body dark wetsuits with aquatic equipment represented entirely by cube geometry: mask, strap, mouthpiece, snorkel, gloves with cuffs, weight belt, tank with valve/bands/hose and swim fins.",
            "diver_a: broader build, dark hair, dark wetsuit with orange stripe, single-lens tinted mask, yellow snorkel, blue fins, silver tank with orange accent and a weight belt.",
            "diver_b: slimmer, slightly shorter, shaved blond hair, dark wetsuit with teal stripe, double-lens tinted mask, white snorkel, red fins, yellow tank with teal accent and a weight belt.",
        ],
        "uncertainties": [
            "Pilot dialogue identifies two male divers but does not establish exact wetsuit colours or equipment finishes; the stripe, mask, snorkel, fin and tank colour combinations are interpretive and chosen to keep the variants clearly distinct.",
            "The tanks are carried on the back (attached to the body group) and are not held or worn on a BCD harness.",
        ],
        "limitations": [
            "Hose, tank and snorkel are static cubes following the torso/head groups; no flexible-tube or transparent-lens rendering is used (lens is a painted tinted cube).",
            "Masks cover the eye area, so the faces of the divers are less visible than on other characters.",
        ],
    },
    {
        "id": "CHR-025", "title": "Motel and Hotel Clerks (2 variants)", "priority": "E", "role": "Background NPCs",
        "variants": ["motel_clerk", "hotel_clerk"], "research": "Researched - hotel clerk designed to brief", "provisional": False,
        "sources": ["pilot", "transcript"],
        "verified": [
            "motel_clerk: the suspicious Jericho motel clerk from the Pilot who reports the Winchesters to the sheriff (actor Cletus Young). Tired older man with short brown-grey side-parted hair and a grey-brown moustache; olive-brown open knit cardigan over a pale-yellow shirt, dark trousers and brown shoes (casual shirt/cardigan/dark trousers/everyday footwear per the brief).",
            "hotel_clerk: professional woman with dark-brown hair swept back into a neat bun; crisp white button-front shirt with a burgundy necktie, a name-badge cube on the left chest, black trousers and black dress shoes (smart shirt/tie/dark trousers per the brief).",
        ],
        "uncertainties": [
            "motel_clerk: the cardigan colour and knit pattern are an interpretive reading of the clerk's night-shift clothing; face is stylised.",
            "hotel_clerk: not a verified named Pilot character; this variant is an original service-worker design created to satisfy the brief's second clerk variant. Outfit and features are interpretive.",
        ],
        "limitations": ["Name badge on the hotel clerk is an abstract bar, not legible text."],
    },
]
