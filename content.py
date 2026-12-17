"""Content banks. Add more facts to facts_extra.json (see README in reply) to avoid repeats."""
import json
import os

# ---------------------------------------------------------------- facts
FACTS = [
    # ---- cats
    {"s": "cat", "t": "Sleeping champions", "x": "Most adult cats sleep between twelve and sixteen hours a day. Part of the reason is that their wild ancestors saved energy for hunting. So when your cat naps all afternoon, it is simply following an old instinct."},
    {"s": "cat", "t": "A nose like a fingerprint", "x": "Every cat has a unique pattern of ridges and bumps on its nose, just like a human fingerprint. No two cat noses are exactly alike. In theory, you could identify a cat by its nose print alone."},
    {"s": "cat", "t": "Super ears", "x": "A cat can rotate each ear independently, up to about one hundred and eighty degrees. Each ear is controlled by around thirty muscles, while a human ear has only about six. That is how a cat can listen in two directions at once."},
    {"s": "cat", "t": "The mystery of purring", "x": "A cat's purr usually has a frequency between about twenty five and one hundred and fifty hertz. Cats purr when they are happy, but also sometimes when they are stressed or hurt. Some researchers think the vibration may help them calm down and recover."},
    {"s": "cat", "t": "Whiskers are sensors", "x": "Whiskers are rooted deep in the skin and packed with nerve endings. They help a cat sense air movement and judge whether a gap is wide enough to squeeze through. A cat's whiskers are roughly as wide as its body."},
    {"s": "cat", "t": "The third eyelid", "x": "Cats have a third eyelid, a thin membrane in the inner corner of each eye. It sweeps across to protect and moisten the eye. If you see it showing a lot, your cat might be sleepy, or it may be worth a check with the vet."},
    {"s": "cat", "t": "Amazing jumpers", "x": "A healthy cat can jump up to about six times its own body length in a single leap. Powerful back legs act like springs. That is why a kitchen counter is hardly a challenge for them."},
    {"s": "cat", "t": "Flexible shoulders", "x": "A cat's collarbone is small and floats freely, held in place by muscle instead of being attached to other bones like ours. This lets a cat's shoulders squeeze through surprisingly narrow spaces. The width of the head is usually the limit."},
    {"s": "cat", "t": "No sweet tooth", "x": "Cats cannot taste sweetness, because they lack a working sweet taste receptor. As meat eaters, they never needed it. So if your cat licks your ice cream, it is probably going for the fat."},
    {"s": "cat", "t": "The slow blink", "x": "A 2020 study found that cats were more likely to approach people who slow blinked at them. Many cat lovers call it a cat kiss. Next time, try slow blinking back and see what happens."},
    {"s": "cat", "t": "More bones than you", "x": "An adult cat has about two hundred and thirty bones, while an adult human has two hundred and six. Many of the extra bones are in the tail and spine. That is part of what makes cats so bendy."},
    {"s": "cat", "t": "Night vision", "x": "Cats have a reflective layer behind the retina called the tapetum lucidum. It bounces light back through the eye, which helps them see in dim light. It is also why cat eyes seem to glow in the dark."},
    {"s": "cat", "t": "Meowing for humans", "x": "Adult cats rarely meow at each other. Scientists believe they mostly meow to communicate with people. Kittens meow to their mothers, and cats seem to keep the habit for their humans."},
    {"s": "cat", "t": "Tail talk", "x": "A cat that walks toward you with its tail held straight up is usually saying hello in a friendly way. A puffed up tail, on the other hand, can mean fear or surprise. Learning tail signals is a great way to understand your cat."},
    {"s": "cat", "t": "Landing on their feet", "x": "Cats have a righting reflex that lets them twist their bodies in mid air. Kittens begin to develop it at just a few weeks old. It helps cats land on their feet, but falls can still cause injuries."},
    {"s": "cat", "t": "Kitten teeth", "x": "Kittens are born without teeth. They grow twenty six baby teeth in their first weeks, and later these are replaced by thirty adult teeth. That is why you might find tiny teeth on the floor during the teething months."},
    {"s": "cat", "t": "A tongue like a comb", "x": "A cat's tongue is covered in tiny backward facing hooks called papillae. They work like a comb to clean fur and lift loose hair. This is also why a cat's lick feels rough like sandpaper."},
    {"s": "cat", "t": "Super hearing", "x": "Cats can hear sounds up to roughly sixty four thousand hertz, far above the twenty thousand hertz that most humans can hear. This helps them detect the high squeaks of mice. Your cat may hear things in your home that you never notice."},
    # ---- dogs
    {"s": "dog", "t": "A nose for everything", "x": "A dog can have up to around three hundred million scent receptors, compared with about six million in a person. The part of a dog's brain that handles smell is also much bigger in proportion. That is why dogs notice scents we never will."},
    {"s": "dog", "t": "Nose prints", "x": "Just like cat noses, every dog has a unique nose print. The pattern of ridges is different for each dog, and nose prints have even been used to identify dogs. Today, a microchip is the more common method."},
    {"s": "dog", "t": "A big vocabulary", "x": "The average dog can learn around one hundred and fifty words, according to psychologist Stanley Coren. A border collie named Chaser learned the names of more than one thousand objects. Dogs may not talk, but they are great listeners."},
    {"s": "dog", "t": "Do dogs dream?", "x": "Dogs have a sleep stage called REM sleep, the same stage in which people dream. During it, many dogs twitch their paws or make soft sounds. Scientists think dogs probably dream about their daily activities."},
    {"s": "dog", "t": "Ultrasonic ears", "x": "Dogs can hear sounds up to about forty five thousand hertz, roughly twice as high as humans can. That is why a dog whistle, which seems silent to us, can call a dog. Dogs also move their ears to pinpoint where a sound is coming from."},
    {"s": "dog", "t": "Fast as a racecar", "x": "A greyhound can run up to about forty five miles per hour, or seventy two kilometers per hour. That makes it the fastest dog breed. Its flexible spine and long legs work like a spring."},
    {"s": "dog", "t": "How dogs see color", "x": "Dogs see fewer colors than humans do. They mostly see shades of blue and yellow and have trouble telling red from green. That orange toy on green grass may look quite dull to your dog."},
    {"s": "dog", "t": "Born with closed eyes", "x": "Puppies are born with their eyes and ear canals closed. Their eyes usually open at around ten to fourteen days. Until then, they rely on smell and touch to find their mother."},
    {"s": "dog", "t": "Puppy teeth", "x": "Puppies have twenty eight baby teeth, which are replaced by forty two adult teeth by around seven months of age. Chewing helps ease the discomfort. That is one reason puppies chew on everything."},
    {"s": "dog", "t": "Sweaty paws", "x": "Dogs sweat a little through their paw pads, but most of their cooling happens by panting. That is why a hot dog needs shade and fresh water. And never leave a dog in a parked car."},
    {"s": "dog", "t": "Tail wagging code", "x": "A wagging tail does not always mean a happy dog. Research suggests that dogs wag more to the right when they feel positive, and more to the left when they feel uneasy. Looking at the whole body is the best way to read a dog."},
    {"s": "dog", "t": "Medical detectives", "x": "Trained dogs can detect many scents, from explosives to certain medical conditions. Studies suggest some dogs can notice changes linked to low blood sugar or an oncoming seizure. Scientists are still learning how reliable this can be."},
    {"s": "dog", "t": "Contagious yawns", "x": "Studies have found that dogs can catch a yawn from a human. Some research suggests they do it more when it is their owner who yawns. Scientists think it may be linked to bonding."},
    {"s": "dog", "t": "Spotless puppies", "x": "Dalmatian puppies are born pure white. Their spots start to appear when they are around two to three weeks old. By adulthood, the spots are fully developed."},
    {"s": "dog", "t": "Why dog noses are wet", "x": "A dog's nose is covered in a thin layer of mucus that helps trap scent particles. Dogs also lick their noses to taste the scents they collected. It is a clever built in scent tool."},
    {"s": "dog", "t": "Love in a look", "x": "A 2015 study in Japan found that when dogs and owners gaze into each other's eyes, both produce more oxytocin, often called the love hormone. It is a loop similar to the one between parents and babies. So the long stare from your dog really is a sign of connection."},
    {"s": "dog", "t": "Born swimmers", "x": "Newfoundlands have webbed toes, a water resistant double coat, and strong muscles. They have been used for water rescues and are known for their love of swimming. Their large paws help them paddle like oars."},
    {"s": "dog", "t": "The barkless dog", "x": "The Basenji is known as the barkless dog. Instead of barking, it makes a yodel like sound called a baroo. The breed originated in central Africa."},
]


def load_facts():
    """Built-in facts plus anything in facts_extra.json: [{"subject":"cat|dog","title":"...","text":"..."}]"""
    facts = list(FACTS)
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "facts_extra.json")
    if os.path.exists(p):
        try:
            for f in json.load(open(p, encoding="utf-8")):
                s = str(f.get("subject", "")).lower()
                if s in ("cat", "dog") and f.get("text"):
                    facts.append({"s": s, "t": f.get("title") or "Did you know?", "x": f["text"]})
        except Exception as e:
            print("facts_extra.json ignored:", e)
    p2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "facts_online.json")
    if os.path.exists(p2):
        try:
            for f in json.load(open(p2, encoding="utf-8")).get("facts", []):
                if f.get("s") in ("cat", "dog") and f.get("x"):
                    facts.append(dict(f))
        except Exception as e:
            print("facts_online.json ignored:", e)
    seen = set()
    out = []
    for f in facts:
        f["id"] = f"{f['s']}:{f['t']}"
        if f["id"] in seen:
            continue
        seen.add(f["id"])
        f.setdefault("src", "")
        out.append(f)
    return out


# ---------------------------------------------------------------- illusions
ILLUSIONS = {
    "ebbinghaus": {
        "name": "Circle Size Illusion", "card": "Which orange circle is bigger?", "label": "SAME SIZE!",
        "q": ["Look at the two orange circles. Which one is bigger, the left one or the right one?",
              "Here are two orange circles with very different neighbors. Which orange circle is larger?"],
        "a": ["Neither! The two orange circles are exactly the same size.",
              "They are identical. Both orange circles are exactly the same size."],
        "e": ["Your brain judges size by comparing an object with what is around it. Big neighbors make a circle look smaller, and tiny neighbors make it look bigger. This is called the Ebbinghaus illusion.",
              "This is the Ebbinghaus illusion. Your brain does not measure sizes on their own, it compares them with the surroundings, and that comparison fools you."]},
    "muller_lyer": {
        "name": "Line Length Illusion", "card": "Which line is longer?", "label": "EQUAL LENGTH!",
        "q": ["Look at these two horizontal lines. Which one is longer, the top line or the bottom line?",
              "Here are two lines with little fins on the ends. Which line is longer?"],
        "a": ["They are exactly the same length.", "Both lines are exactly the same length, even though they do not look it."],
        "e": ["This is the Muller-Lyer illusion. The fins at the ends act like the corners of a building, and one popular explanation is that your brain reads them as depth cues, which changes how long the line seems.",
              "This is the Muller-Lyer illusion, one of the most famous illusions ever. Even when you know the lines are equal, it is almost impossible to stop seeing them as different."]},
    "cafe_wall": {
        "name": "Cafe Wall Illusion", "card": "Are the lines straight or sloped?", "label": "ALL PARALLEL!",
        "q": ["Look at the horizontal lines between the rows of tiles. Are they sloping, or are they straight and parallel?",
              "The gray lines between these rows of tiles look tilted. Are they really?"],
        "a": ["They are perfectly straight and parallel.", "Every one of those lines is perfectly straight and parallel."],
        "e": ["This is the cafe wall illusion. The shifted rows of black and white tiles trick your brain into seeing the lines as tilted. It was named after a real cafe wall in Bristol, England.",
              "This is the cafe wall illusion. The staggered tiles confuse the way your visual system detects edges, so straight lines seem to lean."]},
    "hermann": {
        "name": "Hidden Dots Illusion", "card": "Do you see gray dots?", "label": "NO GRAY DOTS!",
        "q": ["Look at the white lines between the black squares. Do you notice gray dots appearing where the lines cross?",
              "Let your eyes wander over this grid. Do you see dark gray spots at the crossings?"],
        "a": ["There are no gray dots at all. Every crossing is pure white.", "The dots are not there. Every single crossing is plain white."],
        "e": ["This is the Hermann grid illusion. Scientists have long linked it to how cells in your eyes compare light from neighboring areas, although the full explanation is still debated. The spots seem to vanish when you look straight at one.",
              "This is the Hermann grid illusion. The gray spots only exist in your visual system, and they tend to disappear right where you look directly."]},
    "vert_horiz": {
        "name": "Vertical Line Illusion", "card": "Which line is longer?", "label": "SAME LENGTH!",
        "q": ["Look at this upside down T. Which line is longer, the vertical one or the horizontal one?",
              "Here is a simple shape made of two lines. Which one is longer, the upright line or the flat line?"],
        "a": ["They are exactly the same length.", "Both lines are exactly the same length."],
        "e": ["This is the vertical horizontal illusion. People tend to overestimate vertical lengths, so the upright line looks longer than it really is.",
              "This is the vertical horizontal illusion. Your brain stretches vertical distances a little, which is why the upright line wins the contest in your mind."]},
    "ponzo": {
        "name": "Railway Illusion", "card": "Which bar is longer?", "label": "SAME LENGTH!",
        "q": ["Two orange bars sit between these converging lines, like a road stretching into the distance. Which bar is longer, the top one or the bottom one?",
              "Look at the two orange bars between the lines. Which one is longer?"],
        "a": ["They are exactly the same length.", "Both bars are exactly the same length."],
        "e": ["This is the Ponzo illusion. The converging lines look like railway tracks, so your brain assumes the top bar is farther away, and it stretches the bar in your mind to make up for that.",
              "This is the Ponzo illusion. Depth clues like converging lines make your brain think the upper bar is farther away, so it must be bigger."]},
    "simul_contrast": {
        "name": "Gray Square Illusion", "card": "Which gray square is lighter?", "label": "SAME GRAY!",
        "q": ["Here are two gray squares, one on a dark background and one on a light background. Which gray square is lighter?",
              "Look at the two gray squares in the middle. One sits on black, one sits on white. Which one is lighter?"],
        "a": ["They are exactly the same shade of gray.", "Both squares are the exact same shade of gray."],
        "e": ["This is simultaneous contrast. Your brain judges brightness by comparing a shape with its surroundings, so the same gray looks lighter on a dark background and darker on a light one.",
              "This is called simultaneous contrast. We never see a color alone, we always see it next to something else, and that changes what we perceive."]},
    "zollner": {
        "name": "Slanted Lines Illusion", "card": "Are the long lines parallel?", "label": "ALL PARALLEL!",
        "q": ["Look at these long horizontal lines covered in little slanted marks. Are the long lines parallel, or do they tilt toward each other?",
              "These long lines seem to lean in different directions. Are they parallel?"],
        "a": ["All of the long lines are perfectly parallel.", "Every long line is perfectly parallel to the others."],
        "e": ["This is the Zollner illusion, named after the astronomer who noticed it in 1860 on a pattern printed on fabric. The small slanted marks pull your perception of the long lines off course.",
              "This is the Zollner illusion. Short crossing marks bend your perception of the main lines, even though the lines never move."]},
    "count_cats": {
        "name": "Count the Cats", "card": "How many cats can you find?", "label": "{count} CATS!",
        "q": ["Time for a counting challenge. Some of these animals are cats, and some are dogs. How many cats can you find?",
              "Here is a crowd of cats and dogs. Count only the cats. How many are there?"],
        "a": ["There are {count} cats hiding in this picture.", "The answer is {count} cats."],
        "e": ["Counting while distracted is harder than it seems, because we can only keep track of a few things at a time. Pointing at the screen helps!",
              "If you got it right, well done. If not, do not worry, because our attention can only follow a handful of objects at once."]},
    "spot_diff": {
        "name": "Spot the Difference", "card": "Spot the difference!", "label": "FOUND IT!",
        "q": ["Look closely at these two photos. They are almost identical, but one small thing has been changed. Can you spot the difference?",
              "Here are two photos, and only one small patch is different. Can you find it?"],
        "a": ["The color of one small patch changed, in the {pos} part of the picture.",
              "The change is a small patch in the {pos} of the picture."],
        "e": ["Spotting changes is hard because your brain does not store every detail of a scene. Scientists call this change blindness, and it happens to everyone.",
              "This effect is called change blindness. We feel like we see everything, but we really only notice what we focus on."]},
}

# ---------------------------------------------------------------- narration banks
INTROS = [
    "Do you really trust your eyes? Let's find out. {n} optical illusions, cute cats and dogs, and one rule: guess before every answer. Here is your first challenge, right now!",
    "Your brain is about to be tricked, and you will only find out after the answer. {n} illusions with cats and dogs are coming up. Ready? Guess first, then listen. Let's go!",
    "Can your eyes beat these {n} illusions? Every round has a cat or dog twist, and the answers might surprise you. Guess before the reveal, and tell me your score in the comments. First one, starting now!",
    "Stop scrolling for a moment, because your eyes are about to be tested. {n} optical illusions, with fun cat and dog facts in between. Make your guess every time. Starting right now!",
    "Quick challenge: look at the screen, and trust nothing you see. {n} illusions with cats and dogs, one round after another. Guess first, then check the answer. Let's go!",
]
LEADS = ["Illusion number {n}.", "Here comes number {n}.", "Okay, illusion number {n}.", "Let's try number {n}.", "Number {n} is next.", "Ready for number {n}?"]
COUNT_LEADS = ["Think about it.", "Take a moment to decide.", "Make your guess.", "Choose your answer now."]
REVEALS = ["Time is up!", "Did you get it?", "Here is the answer.", "Let's see how you did.", "Moment of truth!"]
FACT_LEADS = {
    "cat": ["Now, a quick cat break.", "Time for a cat fact.", "Here is something about cats.", "Let's meet our feline friends for a moment."],
    "dog": ["Now, a quick dog break.", "Time for a dog fact.", "Here is something about dogs.", "Let's meet our four legged friends for a moment."],
}
TRANSITIONS = ["Ready for the next one?", "Let's keep going.", "Now, back to the illusions.", "Get your eyes ready.", "The next one is sneaky.", "Don't blink, here comes another one.", "Let's see if you can do better on the next one."]
REMINDERS = [
    "By the way, if you are enjoying this, a quick subscribe helps the channel a lot.",
    "If you like brain teasers and cute pets, consider subscribing so you do not miss the next video.",
    "A quick reminder to subscribe if you want more illusions like these.",
    "If this is making you smile, tapping the subscribe button is the best way to support us.",
    "Enjoying the challenge? Subscribe for more cats, dogs, and illusions.",
]
OUTROS = [
    "And that was the last illusion! How many did you get right? Tell us your score in the comments, and let us know which illusion fooled you the most. If you enjoyed this video, please subscribe and like it, and I will see you in the next one. Goodbye!",
    "That's all for today! I hope your eyes survived. Write your score in the comments, and if you want more optical illusions with cats and dogs, subscribe and turn on notifications. See you soon!",
    "You made it to the end! Did the illusions fool you, or did you beat them all? Share your score in the comments, and subscribe if you want another round tomorrow. Thank you for watching!",
]

# ---------------------------------------------------------------- titles / seo
TITLES = [
    "Can You Beat Your Brain? {n} Cat & Dog Optical Illusions",
    "{n} Optical Illusions With Cats & Dogs That Fool Your Eyes",
    "Test Your Eyes: Cat & Dog Optical Illusions + Fun Facts",
    "Cats vs Dogs: Optical Illusions Quiz for Your Brain",
    "Can You Spot the Trick? Cat & Dog Brain Teasers",
    "Your Eyes Are Lying! Cat & Dog Optical Illusions",
    "Optical Illusions Quiz With Cute Cats & Dogs ({n} Rounds)",
    "Only Your Brain Can Solve These Cat & Dog Illusions",
]
THUMB_TEXTS = ["BRAIN TEST", "CAN YOU SEE IT?", "EYES FOOLED?", "TRICK YOUR EYES", "SPOT THE TRICK"]
TAGS = ["optical illusions", "cat optical illusion", "dog optical illusion", "cats and dogs", "brain teaser",
        "test your eyes", "visual illusion", "spot the difference", "cute cats", "cute dogs", "illusion quiz",
        "cat facts", "dog facts", "brain games"]
HASHTAGS = "#OpticalIllusion #Cats #Dogs"

CAT_QUERIES = ["cat", "kitten", "cat playing", "cat portrait", "cute cat", "cat sitting", "kitten playing", "cat close up"]
DOG_QUERIES = ["dog", "puppy", "dog running", "dog portrait", "cute dog", "puppy playing", "dog sitting", "dog close up"]

NEXT_UP = ["Coming up next: {c}", "Next challenge: {c}", "Here is the next one: {c}", "Get ready for the next round: {c}"]
NEXT_FINAL = "Next is the final illusion. {c}"
ENGAGE = [
    "How many have you got right so far? Tell me in the comments.",
    "Be honest, did that one fool you? Write yes or no in the comments.",
    "Keep your score going, and share it in the comments at the end.",
]
