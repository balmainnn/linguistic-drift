"""Deterministic builder for synthetic research stimuli (8 profiles x 11 versions = 88 samples)."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent

PROFILES: list[dict[str, object]] = [
    {
        "profile_id": "tech_docs",
        "profile_name": "Concise Technical Docs",
        "r0": (
            "Configure the worker pool before starting the scheduler. Set max_concurrency to four. "
            "If memory exceeds 80%, the daemon drops queued jobs and logs code E_MEM_CAP. "
            "Check `/var/log/worker.log` first. Never restart the broker without draining active sockets. "
            "Timeout defaults to 1500 ms. Override it with `--timeout` only during batch backfills. "
            "Short retries fail fast; long retries stall downstream consumers."
        ),
        "ord": [
            (
                "Ensure that you configure the worker pool prior to starting the scheduler, setting max_concurrency to four. "
                "When memory utilization exceeds 80%, the daemon drops queued jobs and records error code E_MEM_CAP. "
                "Inspect `/var/log/worker.log` as an initial diagnostic step, and avoid restarting the broker without draining active sockets. "
                "The timeout parameter defaults to 1500 ms, which can be overridden via `--timeout` during batch backfills. "
                "Short retries fail rapidly, whereas extended retries can stall downstream consumers."
            ),
            (
                "Before initializing the scheduler, administrators should properly configure the worker pool and set max_concurrency to four. "
                "If system memory utilization rises above 80%, the background daemon drops queued jobs and records error code E_MEM_CAP. "
                "Operators should inspect `/var/log/worker.log` first and ensure active sockets are drained before restarting the broker. "
                "By default, the timeout is 1500 ms, though `--timeout` may be adjusted during batch backfills. "
                "Short retry intervals fail rapidly, while longer intervals risk stalling downstream consumers."
            ),
            (
                "Proper configuration of the worker pool is essential prior to initializing the scheduler, including setting max_concurrency to four. "
                "Should memory utilization exceed 80%, the daemon automatically drops queued jobs and logs error code E_MEM_CAP. "
                "As a primary diagnostic step, review `/var/log/worker.log` and refrain from restarting the broker until active sockets are drained. "
                "While the default timeout is 1500 ms, the `--timeout` flag enables overrides for batch backfill operations. "
                "Shorter retry windows promote rapid failure detection, whereas prolonged retries may impede downstream consumers."
            ),
            (
                "To maintain system stability, it is important to configure the worker pool appropriately before initializing the scheduler, with max_concurrency set to four. "
                "In scenarios where memory utilization surpasses 80%, the daemon safeguards stability by dropping queued jobs and logging E_MEM_CAP. "
                "Administrators should begin troubleshooting by reviewing `/var/log/worker.log` and ensuring all active sockets are drained prior to any broker restart. "
                "Although the standard timeout is 1500 ms, batch backfill workflows can utilize the `--timeout` parameter to adjust this threshold. "
                "Balancing retry durations is critical, as brief retries fail quickly while extended retries can create bottlenecks for downstream consumers."
            ),
            (
                "In modern distributed architectures, configuring the worker pool prior to scheduler initialization is a foundational practice, typically beginning with setting max_concurrency to four. "
                "When memory utilization exceeds the 80% threshold, the daemon protects overall system health by dropping queued jobs and recording diagnostic code E_MEM_CAP. "
                "Effective incident response requires examining `/var/log/worker.log` first and verifying that active sockets have been completely drained before restarting the broker. "
                "Furthermore, while the baseline timeout defaults to 1500 ms, the `--timeout` option provides necessary flexibility during large-scale batch backfill operations. "
                "Ultimately, tuning retry policies involves a clear trade-off: concise retry intervals accelerate failure isolation, whereas prolonged intervals risk degrading downstream consumer throughput."
            ),
        ],
        "sty": [
            (
                "Configure the worker pool before starting the scheduler. Set `max_concurrency` to four. "
                "If memory exceeds 80%, the daemon drops queued jobs and logs `E_MEM_CAP`. "
                "Check `/var/log/worker.log` first. Never restart the broker without draining active sockets. "
                "Timeout defaults to 1500 ms; override it with `--timeout` only during batch backfills. "
                "Short retries fail fast; long retries stall downstream consumers."
            ),
            (
                "Configure the worker pool before starting the scheduler. Set `max_concurrency` to 4. "
                "If memory exceeds 80%, the daemon drops queued jobs and logs `E_MEM_CAP`. "
                "Check `/var/log/worker.log` first. Never restart the broker without draining active sockets. "
                "Default timeout is 1500 ms; override with `--timeout` only during batch backfills. "
                "Short retries fail fast; long retries stall downstream consumers."
            ),
            (
                "Configure the worker pool before starting the scheduler. Set `max_concurrency` to 4. "
                "When memory exceeds 80%, the daemon drops queued jobs and logs `E_MEM_CAP`. "
                "Check `/var/log/worker.log` first. Never restart the broker without draining active sockets. "
                "Timeout defaults to 1500 ms; pass `--timeout` only during batch backfills. "
                "Short retries fail fast; long retries stall downstream consumers."
            ),
            (
                "Configure the worker pool before starting the scheduler. Set `max_concurrency` to 4. "
                "When memory exceeds 80%, the daemon drops queued jobs and logs `E_MEM_CAP`. "
                "Inspect `/var/log/worker.log` first. Never restart the broker before draining active sockets. "
                "Timeout defaults to 1500 ms; pass `--timeout` only during batch backfills. "
                "Short retries fail fast; long retries stall downstream consumers."
            ),
            (
                "Configure the worker pool before starting the scheduler. Set `max_concurrency` to 4. "
                "When memory exceeds 80%, the daemon drops queued jobs and logs `E_MEM_CAP`. "
                "Inspect `/var/log/worker.log` first. Never restart the broker before draining active sockets. "
                "Timeout defaults to 1500 ms; use `--timeout` only during batch backfills. "
                "Short retries fail fast; long retries stall downstream consumers."
            ),
        ],
    },
    {
        "profile_id": "personal_essay",
        "profile_name": "Reflective Personal Essay",
        "r0": (
            "I kept my grandmother's chipped blue mug on my desk for six years, long after the handle cracked. "
            "Why? Maybe because throwing it away felt like admitting I had already forgotten the sound of her kitchen at dawn. "
            "Every morning I poured dark coffee into it anyway—careful not to tilt it too far—and watched steam curl past my keyboard. "
            "We pretend objects don't hold our memories, yet we panic when one slips from wet hands. "
            "Last Tuesday it finally broke in the sink. I stood there for ten quiet minutes, surprised by how light the counter looked."
        ),
        "ord": [
            (
                "I kept my grandmother's chipped blue mug on my desk for six years, even after the handle cracked. "
                "Perhaps discarding it felt like admitting I had forgotten the quiet atmosphere of her kitchen at dawn. "
                "Each morning I poured coffee into it carefully and watched the steam rise past my keyboard. "
                "People often assume objects do not hold memories, yet we still feel a sense of loss when one breaks. "
                "Last Tuesday it finally shattered in the sink, leaving me standing quietly and noticing how bare the counter looked."
            ),
            (
                "For six years, I kept my grandmother's chipped blue mug on my desk, long after its handle had cracked. "
                "Discarding it seemed akin to acknowledging that my memories of her kitchen at dawn were fading. "
                "Every morning, I carefully poured coffee into the mug and observed the steam rising beside my keyboard. "
                "Although we frequently tell ourselves that physical objects do not carry our memories, losing them still evokes unexpected grief. "
                "When it finally broke in the sink last Tuesday, I paused in silence, struck by how empty the counter appeared."
            ),
            (
                "Personal keepsakes often carry meaning far beyond their practical utility, as illustrated by my grandmother's chipped blue mug, which remained on my desk for six years after its handle cracked. "
                "Parting with the mug felt like conceding that memories of her early-morning kitchen had begun to fade. "
                "Each morning, pouring coffee into it became a quiet ritual as steam drifted past my workspace. "
                "While individuals often claim that material objects are merely symbolic, their sudden loss can still provoke genuine emotional resonance. "
                "After the mug finally broke in the sink last Tuesday, the newly bare counter prompted a moment of quiet reflection."
            ),
            (
                "Everyday objects frequently serve as anchors for personal memory, a dynamic exemplified by keeping my grandmother's chipped blue mug on a desk for six years despite its cracked handle. "
                "Letting go of such an item can feel like acknowledging the gradual erosion of cherished recollections, such as mornings spent in her kitchen. "
                "Through the daily routine of pouring coffee and watching steam rise near the keyboard, the mug maintained a subtle connection to the past. "
                "Even when people recognize that belongings do not literally contain memories, accidental breakage often reveals lingering emotional attachment. "
                "When the mug finally shattered last Tuesday, the sudden emptiness of the counter underscored how deeply small rituals shape our sense of continuity."
            ),
            (
                "In the study of everyday life, modest household objects often function as tangible vessels for memory and continuity, much like a chipped blue mug kept on a workspace for six years after its handle fractured. "
                "Reluctance to discard such keepsakes reflects a broader human tendency to associate physical artifacts with the preservation of personal history and familiar spaces. "
                "Through the consistent morning ritual of brewing coffee and observing steam rise beside a desk, ordinary routines quietly sustain emotional connections across time. "
                "Although rational reflection suggests that memories reside in the mind rather than in ceramic or glass, the unexpected loss of a meaningful artifact frequently elicits genuine sadness. "
                "Ultimately, when the mug finally broke and left the counter noticeably bare, the moment highlighted both the fragility of material keepsakes and the enduring resilience of remembrance."
            ),
        ],
        "sty": [
            (
                "I kept my grandmother's chipped blue mug on my desk for six years, long after the handle cracked. "
                "Why? Maybe because throwing it out felt like admitting I'd already forgotten the sound of her kitchen at dawn. "
                "Every morning I poured dark coffee into it anyway—careful not to tilt it too far—and watched steam curl past my keyboard. "
                "We pretend objects don't hold our memories, yet we panic when one slips from wet hands. "
                "Last Tuesday it finally broke in the sink, and I stood there for ten quiet minutes, surprised by how light the counter looked."
            ),
            (
                "I kept my grandmother's chipped blue mug on my desk for six years, long after the handle cracked. "
                "Why? Maybe because throwing it out felt like admitting I'd already forgotten her kitchen at dawn. "
                "Every morning I poured dark coffee into it anyway—careful not to tilt it too far—and watched steam curl past my keyboard. "
                "We like to pretend objects don't hold our memories, yet we still panic when one slips from wet hands. "
                "Last Tuesday it finally broke in the sink; I stood there ten quiet minutes, surprised by how light the counter looked."
            ),
            (
                "I kept my grandmother's chipped blue mug on my desk for six years, long after its handle cracked. "
                "Why? Maybe because throwing it out felt like admitting I'd already forgotten her kitchen at dawn. "
                "Every morning I poured dark coffee into it anyway—careful not to tilt it too far—and watched steam curl past my keyboard. "
                "We pretend objects don't hold memories, yet we panic when one slips from wet hands. "
                "Last Tuesday it broke in the sink, and I stood there for ten quiet minutes, surprised by how light the counter looked."
            ),
            (
                "I kept my grandmother's chipped blue mug on my desk for six years, long after its handle cracked. "
                "Why? Maybe because throwing it away felt like admitting I'd forgotten her kitchen at dawn. "
                "Every morning I poured dark coffee into it anyway—careful not to tilt it too far—and watched steam curl past my keyboard. "
                "We tell ourselves objects don't hold memories, yet we still panic when one slips from wet hands. "
                "Last Tuesday it broke in the sink, and I stood there for ten quiet minutes, surprised by how light the counter looked."
            ),
            (
                "I kept my grandmother's chipped blue mug on my desk for six years, long after its handle cracked. "
                "Why? Maybe because throwing it away felt like admitting I'd forgotten her kitchen at dawn. "
                "Every morning I poured dark coffee into it anyway—careful not to tilt it too far—and watched steam curl past my keyboard. "
                "We tell ourselves objects don't hold memories, yet we panic when one slips from wet hands. "
                "Last Tuesday it finally broke in the sink, and I stood there for ten quiet minutes, surprised by how light the counter looked."
            ),
        ],
    },
    {
        "profile_id": "academic_arg",
        "profile_name": "Academic Argumentative",
        "r0": (
            "Although algorithmic curation optimizes short-term engagement metrics, it systematically narrows epistemic diversity across public spheres. "
            "When ranking architectures reward immediate click-through signals, minority viewpoints that require contextual elaboration are structurally penalized. "
            "Consequently, deliberative norms erode not through overt censorship, but via silent distributional shifts in visibility. "
            "Empirical audits of recommender feedback loops confirm that homogeneous exposure reinforces prior attitudes rather than cultivating civic friction. "
            "Therefore, platform governance must prioritize pluralistic exposure objectives over engagement-maximizing surrogates."
        ),
        "ord": [
            (
                "While algorithmic curation effectively optimizes short-term engagement metrics, it also tends to narrow epistemic diversity in public discourse. "
                "Because ranking systems reward immediate clicks, nuanced minority viewpoints that require deeper context often receive less visibility. "
                "As a result, deliberative norms weaken not through explicit censorship, but through gradual shifts in content distribution. "
                "Empirical studies of recommender feedback loops indicate that homogeneous exposure reinforces existing beliefs rather than encouraging constructive debate. "
                "Accordingly, platform governance should balance engagement goals with pluralistic exposure objectives."
            ),
            (
                "Algorithmic curation plays a dual role in digital communication, enhancing short-term engagement while simultaneously narrowing epistemic diversity. "
                "When ranking models prioritize rapid user clicks, complex minority perspectives requiring contextual explanation frequently lose visibility. "
                "This dynamic gradually weakens deliberative norms through subtle distributional shifts rather than direct censorship. "
                "Research on recommender feedback loops demonstrates that uniform content exposure tends to reinforce existing viewpoints while reducing exposure to constructive disagreement. "
                "To address these trade-offs, platform governance should integrate pluralistic exposure metrics alongside traditional engagement indicators."
            ),
            (
                "In contemporary digital platforms, algorithmic curation demonstrates a clear tension between optimizing short-term engagement and preserving epistemic diversity. "
                "Ranking architectures designed around immediate click-through signals often underrepresent nuanced perspectives that require sustained contextual engagement. "
                "Consequently, the erosion of deliberative norms occurs through systematic shifts in visibility rather than overt editorial intervention. "
                "Empirical investigations of recommender systems indicate that repeated exposure to similar viewpoints can reinforce prior attitudes and limit exposure to diverse arguments. "
                "Balancing these outcomes requires governance frameworks that weigh pluralistic content distribution alongside user engagement."
            ),
            (
                "Across modern information ecosystems, algorithmic curation highlights an important balance between maximizing user engagement and sustaining broad epistemic diversity. "
                "When automated ranking models rely heavily on immediate interaction signals, complex or minority viewpoints that demand contextual depth may receive reduced prominence. "
                "Over time, these distributional patterns can subtly reshape deliberative discourse without any explicit form of censorship. "
                "Empirical research into recommender feedback loops suggests that homogeneous information streams tend to strengthen existing perspectives while diminishing opportunities for constructive civic exchange. "
                "Thoughtful platform governance should therefore pursue pluralistic exposure standards that complement conventional engagement metrics."
            ),
            (
                "In the broader landscape of digital media governance, algorithmic curation illustrates a persistent trade-off between short-term engagement optimization and long-term epistemic diversity. "
                "Because automated ranking systems frequently prioritize immediate user interactions, nuanced perspectives requiring extended contextualization can become less visible over time. "
                "Rather than operating through explicit censorship, this structural dynamic gradually reshapes public deliberation through incremental shifts in content distribution. "
                "Empirical analyses of recommender feedback loops indicate that homogeneous exposure patterns often reinforce existing attitudes, underscoring the value of constructive exposure to differing views. "
                "Ultimately, developing balanced platform governance requires integrating pluralistic exposure objectives with responsible engagement metrics to support healthy public discourse."
            ),
        ],
        "sty": [
            (
                "Although algorithmic curation optimizes short-term engagement metrics, it systematically narrows epistemic diversity across public spheres. "
                "When ranking architectures reward immediate click-through signals, minority viewpoints requiring contextual elaboration are structurally penalized. "
                "Consequently, deliberative norms erode not through overt censorship, but via silent distributional shifts in visibility. "
                "Empirical audits of recommender feedback loops confirm that homogeneous exposure reinforces prior attitudes rather than cultivating civic friction. "
                "Therefore, platform governance must prioritize pluralistic exposure objectives over engagement-maximizing surrogates."
            ),
            (
                "Although algorithmic curation optimizes short-term engagement metrics, it systematically narrows epistemic diversity across public spheres. "
                "When ranking architectures reward immediate click-through signals, minority viewpoints requiring contextual elaboration are structurally penalized. "
                "Consequently, deliberative norms erode not through overt censorship, but through silent distributional shifts in visibility. "
                "Empirical audits of recommender feedback loops confirm that homogeneous exposure reinforces prior attitudes rather than cultivating civic friction. "
                "Platform governance must therefore prioritize pluralistic exposure objectives over engagement-maximizing surrogates."
            ),
            (
                "Although algorithmic curation optimizes short-term engagement metrics, it systematically narrows epistemic diversity across public spheres. "
                "When ranking architectures reward immediate click-through signals, minority viewpoints requiring contextual elaboration face structural penalties. "
                "Consequently, deliberative norms erode not through overt censorship, but through silent distributional shifts in visibility. "
                "Empirical audits of recommender feedback loops confirm that homogeneous exposure reinforces prior attitudes rather than cultivating civic friction. "
                "Platform governance must therefore prioritize pluralistic exposure objectives over engagement-maximizing surrogates."
            ),
            (
                "Although algorithmic curation optimizes short-term engagement metrics, it systematically narrows epistemic diversity across public spheres. "
                "When ranking architectures reward immediate click-through signals, minority viewpoints requiring contextual elaboration face structural penalties. "
                "Deliberative norms thus erode not through overt censorship, but through silent distributional shifts in visibility. "
                "Empirical audits of recommender feedback loops confirm that homogeneous exposure reinforces prior attitudes rather than cultivating civic friction. "
                "Platform governance must therefore prioritize pluralistic exposure objectives over engagement-maximizing surrogates."
            ),
            (
                "Although algorithmic curation optimizes short-term engagement metrics, it systematically narrows epistemic diversity across public spheres. "
                "When ranking architectures reward immediate click-through signals, minority viewpoints requiring contextual elaboration face structural penalties. "
                "Deliberative norms thus erode not via overt censorship, but through silent distributional shifts in visibility. "
                "Empirical audits of recommender feedback loops confirm that homogeneous exposure reinforces prior attitudes rather than cultivating civic friction. "
                "Platform governance must therefore prioritize pluralistic exposure objectives over engagement-maximizing surrogates."
            ),
        ],
    },
    {
        "profile_id": "informal_conv",
        "profile_name": "Informal Conversational",
        "r0": (
            "Honestly, I don't get why everyone loves giant open-plan offices! You sit down to focus, and boom—someone's microwave popcorn hits the air while two people argue about lunch right behind you. "
            "Sure, collaboration sounds great on a brochure. In real life? We just put on giant headphones and Slack each other from three feet away. "
            "Give me a door I can actually shut! Even a tiny closet with a decent lamp beats pretending a beanbag is a quiet workspace."
        ),
        "ord": [
            (
                "It is hard to understand why open-plan offices remain so popular. You sit down to concentrate, and someone's microwave popcorn or a nearby conversation immediately breaks your focus. "
                "Collaboration sounds appealing in theory, yet in practice many employees simply wear headphones and message each other on Slack from a few feet away. "
                "Having an actual door to close is far more helpful, and even a small private room with good lighting outperforms a casual beanbag area."
            ),
            (
                "Many people question why open-plan offices continue to be widely adopted. When trying to focus, everyday distractions such as office kitchen odors or nearby conversations can quickly interrupt productivity. "
                "While collaboration is often promoted as a major benefit, workers frequently rely on headphones and digital messaging even when seated close together. "
                "A private room with a door and adequate lighting generally provides a more effective work environment than informal lounge seating."
            ),
            (
                "Open-plan office layouts present noticeable challenges for sustained concentration. Although designed to encourage collaboration, shared workspaces often expose employees to ambient noise and frequent interruptions. "
                "In response, many team members use noise-canceling headphones and communicate through chat applications despite sitting in close proximity. "
                "Providing enclosed, well-lit rooms typically supports focused work more effectively than open seating arrangements."
            ),
            (
                "The widespread adoption of open-plan office designs highlights a recurring tension between spontaneous collaboration and individual concentration. "
                "While open layouts are intended to foster communication, everyday sensory distractions in shared spaces can disrupt deep focus. "
                "Consequently, employees often adapt by wearing headphones and relying on digital messaging platforms even when working nearby. "
                "Dedicated, quiet workspaces with proper lighting frequently offer better support for concentration than informal communal areas."
            ),
            (
                "In contemporary workplace design, open-plan offices illustrate an ongoing balance between encouraging team collaboration and protecting individual focus. "
                "Although shared layouts aim to streamline communication, ambient noise and frequent interruptions can make sustained concentration difficult for many employees. "
                "As a practical adaptation, workers commonly rely on headphones and digital messaging tools to recreate personal boundaries within open environments. "
                "Ultimately, providing enclosed, well-lit quiet spaces alongside collaborative zones offers a more balanced approach to modern office productivity."
            ),
        ],
        "sty": [
            (
                "Honestly, I still don't get why everyone loves giant open-plan offices! You sit down to focus, and boom—someone's microwave popcorn hits the air while two coworkers argue about lunch behind you. "
                "Sure, collaboration sounds great on a brochure. In real life? We just put on giant headphones and Slack each other from three feet away. "
                "Give me a door I can shut! Even a tiny closet with a decent lamp beats pretending a beanbag is a quiet workspace."
            ),
            (
                "Honestly, I still don't get why everyone loves giant open-plan offices! You sit down to focus, and boom—someone's popcorn hits the air while two coworkers argue about lunch right behind you. "
                "Sure, collaboration sounds great on a brochure. In real life? We put on giant headphones and Slack each other from three feet away. "
                "Give me a door I can shut! Even a tiny closet with a decent lamp beats pretending a beanbag counts as a quiet workspace."
            ),
            (
                "Honestly, I don't get why everyone loves giant open-plan offices! You sit down to focus, and boom—someone's popcorn hits the air while two coworkers argue about lunch right behind you. "
                "Sure, collaboration sounds great on a brochure. In real life? We put on giant headphones and Slack each other from three feet away. "
                "Give me a door I can shut! Even a tiny closet with a good lamp beats pretending a beanbag counts as a quiet workspace."
            ),
            (
                "Honestly, I don't get why everyone loves giant open-plan offices! You sit down to focus, and boom—someone's popcorn hits the air while two coworkers debate lunch right behind you. "
                "Sure, collaboration sounds great on a brochure. In real life? We put on giant headphones and Slack each other from three feet away. "
                "Give me a door I can shut! Even a tiny closet with a good lamp beats pretending a beanbag is a quiet workspace."
            ),
            (
                "Honestly, I don't get why everyone loves giant open-plan offices! You sit down to focus, and boom—someone's popcorn hits the air while two coworkers debate lunch right behind you. "
                "Sure, collaboration sounds great on a brochure. In real life? We just put on giant headphones and Slack each other from three feet away. "
                "Give me a door I can shut! Even a tiny closet with a good lamp beats pretending a beanbag is a quiet workspace."
            ),
        ],
    },
    {
        "profile_id": "journalistic",
        "profile_name": "Journalistic Reporting",
        "r0": (
            "City transit officials voted 5-2 on Thursday to delay the Eastside rail extension by fourteen months, citing rising steel costs and utility relocation disputes. "
            "Commuters along the corridor currently face 45-minute bus transfers during peak hours. "
            "\"We cannot sign blank checks while substation permits remain stalled,\" board chair Elena Morales told reporters after the hearing. "
            "Contractors will submit revised bids by November 15, though neighborhood merchants warn another winter of lane closures could force smaller shops to close."
        ),
        "ord": [
            (
                "On Thursday, city transit officials voted 5-2 to postpone the Eastside rail extension by fourteen months, pointing to higher steel prices and ongoing utility relocation issues. "
                "Along the corridor, commuters currently experience 45-minute bus transfers during peak travel times. "
                "Board chair Elena Morales stated after the hearing that officials cannot commit funds while substation permits remain unresolved. "
                "Contractors are scheduled to submit updated bids by November 15, while local merchants express concern that extended lane closures could threaten small businesses."
            ),
            (
                "City transit officials decided in a 5-2 vote on Thursday to delay the Eastside rail extension by fourteen months due to rising steel costs and utility relocation challenges. "
                "Residents commuting along the corridor currently contend with 45-minute bus transfers during busy periods. "
                "Following the hearing, board chair Elena Morales emphasized the need for fiscal caution while substation permits remain pending. "
                "Updated contractor bids are expected by November 15, even as local business owners voice concern over the economic impact of continued lane closures."
            ),
            (
                "In a 5-2 decision on Thursday, city transit officials approved a fourteen-month delay for the Eastside rail extension, citing increased material expenses and utility coordination hurdles. "
                "Commuters in the area currently rely on 45-minute bus transfers during peak hours. "
                "Board chair Elena Morales noted after the meeting that financial commitments must wait until substation permitting is finalized. "
                "While contractors prepare revised bids for November 15, neighborhood businesses continue to weigh the potential strain of prolonged construction."
            ),
            (
                "City transit officials voted 5-2 on Thursday to defer the Eastside rail extension by fourteen months, balancing rising steel expenses and utility relocation complexities against project timelines. "
                "Commuters along the route currently navigate 45-minute peak-hour bus transfers while awaiting improved transit options. "
                "After the hearing, board chair Elena Morales underscored the importance of responsible budgeting until substation permits are secured. "
                "As contractors work toward a November 15 deadline for revised bids, local merchants and planners face ongoing discussions regarding the effects of extended lane closures."
            ),
            (
                "Addressing fiscal and logistical pressures, city transit officials voted 5-2 on Thursday to postpone the Eastside rail extension by fourteen months amid rising steel costs and utility relocation delays. "
                "The decision affects commuters who currently endure 45-minute bus transfers during peak hours and underscores the challenges of large-scale urban infrastructure projects. "
                "Board chair Elena Morales emphasized the importance of prudent financial oversight while substation permits remain under review. "
                "Looking ahead, revised contractor bids due November 15 will help clarify the project's trajectory, even as neighborhood stakeholders seek to balance long-term transit gains with near-term disruptions for local businesses."
            ),
        ],
        "sty": [
            (
                "City transit officials voted 5-2 on Thursday to delay the Eastside rail extension by 14 months, citing rising steel costs and utility relocation disputes. "
                "Commuters along the corridor currently face 45-minute bus transfers during peak hours. "
                "\"We cannot sign blank checks while substation permits remain stalled,\" board chair Elena Morales told reporters after the hearing. "
                "Contractors will submit revised bids by Nov. 15, though neighborhood merchants warn another winter of lane closures could force smaller shops to close."
            ),
            (
                "City transit officials voted 5-2 on Thursday to delay the Eastside rail extension by 14 months, citing higher steel costs and utility relocation disputes. "
                "Commuters along the corridor currently face 45-minute bus transfers during peak hours. "
                "\"We cannot sign blank checks while substation permits remain stalled,\" board chair Elena Morales told reporters after the hearing. "
                "Contractors will submit revised bids by Nov. 15, while neighborhood merchants warn another winter of lane closures could force small shops to close."
            ),
            (
                "City transit officials voted 5-2 on Thursday to delay the Eastside rail extension by 14 months, citing higher steel costs and utility relocation disputes. "
                "Commuters along the corridor still face 45-minute bus transfers during peak hours. "
                "\"We cannot sign blank checks while substation permits remain stalled,\" board chair Elena Morales told reporters after the hearing. "
                "Contractors will file revised bids by Nov. 15, while neighborhood merchants warn another winter of lane closures could force small shops to close."
            ),
            (
                "City transit officials voted 5-2 on Thursday to delay the Eastside rail extension by 14 months, citing higher steel costs and utility relocation disputes. "
                "Commuters along the corridor still face 45-minute bus transfers at peak hours. "
                "\"We cannot sign blank checks while substation permits remain stalled,\" board chair Elena Morales told reporters after the hearing. "
                "Contractors will file revised bids by Nov. 15, while local merchants warn another winter of lane closures could force small shops to close."
            ),
            (
                "City transit officials voted 5-2 on Thursday to delay the Eastside rail extension by 14 months, citing higher steel costs and utility relocation disputes. "
                "Commuters along the corridor still face 45-minute bus transfers at peak hours. "
                "\"We cannot sign blank checks while substation permits remain stalled,\" board chair Elena Morales told reporters after the hearing. "
                "Contractors will file revised bids by Nov. 15; local merchants warn another winter of lane closures could force small shops to close."
            ),
        ],
    },
    {
        "profile_id": "research_notes",
        "profile_name": "Analytical Research Notes",
        "r0": (
            "Run 14B: learning rate 3e-4, cosine decay, batch 64; validation loss plateaus at step 18k (0.412 vs 0.409 in 14A). "
            "Why the gap? Suspect gradient clipping at 1.0 suppresses late-stage updates—need ablation at 0.5 and 2.0. "
            "Also note: tokenizer merges split hyphenated compounds inconsistently (check `sub-word` vs `subword`). "
            "Do not extrapolate from n=3 seeds; variance across seeds (SD=0.018) exceeds the delta."
        ),
        "ord": [
            (
                "In Run 14B (learning rate 3e-4, cosine decay, batch size 64), validation loss plateaus around step 18k at 0.412, compared to 0.409 in Run 14A. "
                "This difference may occur because gradient clipping at 1.0 suppresses late-stage updates, warranting an ablation study at 0.5 and 2.0. "
                "Additionally, the tokenizer appears to split hyphenated compounds inconsistently, such as `sub-word` versus `subword`. "
                "Because the standard deviation across three seeds (0.018) exceeds the observed difference, these results should not be over-interpreted."
            ),
            (
                "During Run 14B, configured with a 3e-4 learning rate, cosine decay, and a batch size of 64, validation loss reached a plateau of 0.412 at step 18k, slightly above the 0.409 observed in Run 14A. "
                "One plausible explanation is that gradient clipping at 1.0 constrains late-stage optimization, suggesting that ablation tests at 0.5 and 2.0 would be informative. "
                "Furthermore, inconsistent tokenizer handling of hyphenated terms such as `sub-word` and `subword` merits inspection. "
                "Given that cross-seed variance (SD=0.018 across three seeds) is larger than the gap, cautious interpretation is advised."
            ),
            (
                "Experimental observations from Run 14B—using a learning rate of 3e-4, cosine decay, and a batch size of 64—indicate that validation loss stabilizes at 0.412 by step 18k, relative to 0.409 in Run 14A. "
                "A potential factor is that gradient clipping at 1.0 may dampen late-stage parameter updates, making follow-up ablations at 0.5 and 2.0 worthwhile. "
                "In addition, minor inconsistencies in how the tokenizer segments hyphenated compounds warrant further review. "
                "Since variance across three random seeds (SD=0.018) exceeds the measured difference, drawing firm conclusions from this sample size would be premature."
            ),
            (
                "Evaluation of Run 14B, conducted with a 3e-4 learning rate, cosine decay schedule, and batch size of 64, shows validation loss plateauing at 0.412 at step 18k compared with 0.409 in Run 14A. "
                "This minor discrepancy could stem from gradient clipping at 1.0 restricting late-stage updates, highlighting the value of targeted ablations at thresholds of 0.5 and 2.0. "
                "Concurrently, auditing tokenizer behavior on hyphenated compounds may clarify potential preprocessing artifacts. "
                "Importantly, because the standard deviation across three seeds (0.018) surpasses the observed delta, these findings remain preliminary."
            ),
            (
                "Empirical analysis of Run 14B, configured with a 3e-4 learning rate, cosine decay, and a batch size of 64, demonstrates that validation loss converges to 0.412 by step 18k compared to 0.409 in Run 14A. "
                "Understanding this subtle divergence requires examining whether gradient clipping at 1.0 constrains late-stage optimization, which can be systematically evaluated through ablation experiments at 0.5 and 2.0. "
                "In parallel, standardizing tokenizer segmentation for hyphenated terms such as `sub-word` and `subword` will ensure greater experimental consistency. "
                "Finally, because observed variance across three seeds (SD=0.018) exceeds the performance delta, rigorous multi-seed evaluation remains essential before drawing broader conclusions."
            ),
        ],
        "sty": [
            (
                "Run 14B: learning rate 3e-4, cosine decay, batch 64; validation loss plateaus at step 18k (0.412 vs. 0.409 in 14A). "
                "Why the gap? Suspect gradient clipping at 1.0 suppresses late-stage updates—need ablation at 0.5 and 2.0. "
                "Also note: tokenizer merges split hyphenated compounds inconsistently (check `sub-word` vs. `subword`). "
                "Do not extrapolate from n=3 seeds; variance across seeds (SD=0.018) exceeds the delta."
            ),
            (
                "Run 14B: LR 3e-4, cosine decay, batch 64; val loss plateaus at step 18k (0.412 vs. 0.409 in 14A). "
                "Why the gap? Suspect gradient clipping at 1.0 suppresses late-stage updates—run ablations at 0.5 and 2.0. "
                "Also note: tokenizer merges split hyphenated compounds inconsistently (check `sub-word` vs. `subword`). "
                "Do not extrapolate from n=3 seeds; across-seed variance (SD=0.018) exceeds the delta."
            ),
            (
                "Run 14B: LR 3e-4, cosine decay, batch 64; val loss plateaus at step 18k (0.412 vs. 0.409 in 14A). "
                "Why the gap? Suspect gradient clipping at 1.0 dampens late-stage updates—run ablations at 0.5 and 2.0. "
                "Also note: tokenizer merges split hyphenated compounds inconsistently (compare `sub-word` vs. `subword`). "
                "Do not extrapolate from n=3 seeds; across-seed variance (SD=0.018) exceeds the delta."
            ),
            (
                "Run 14B: LR 3e-4, cosine decay, batch 64; val loss plateaus at step 18k (0.412 vs. 0.409 in 14A). "
                "Why the gap? Suspect gradient clipping at 1.0 dampens late-stage updates—run ablations at 0.5 and 2.0. "
                "Note also: tokenizer merges split hyphenated compounds inconsistently (compare `sub-word` vs. `subword`). "
                "Do not extrapolate from n=3 seeds; across-seed variance (SD=0.018) exceeds the delta."
            ),
            (
                "Run 14B: LR 3e-4, cosine decay, batch 64; val loss plateaus at step 18k (0.412 vs. 0.409 in 14A). "
                "Why the gap? Suspect gradient clipping at 1.0 dampens late-stage updates—run ablations at 0.5 and 2.0. "
                "Note: tokenizer merges split hyphenated compounds inconsistently (compare `sub-word` vs. `subword`). "
                "Do not extrapolate from n=3 seeds; across-seed variance (SD=0.018) exceeds the delta."
            ),
        ],
    },
    {
        "profile_id": "narrative",
        "profile_name": "Narrative Storytelling",
        "r0": (
            "Rain hammered the tin roof of the boathouse. Mara waited. "
            "Across the inlet, a single yellow lantern bobbed twice and vanished behind the reeds, leaving only the cold slap of dark water against pilings that smelled of salt and old tar. "
            "She checked the brass compass in her palm—broken since October—and stepped onto the wet planks anyway. "
            "No horn sounded. Only gulls, startled from the pilings, wheeled upward into the fog."
        ),
        "ord": [
            (
                "Rain fell steadily onto the tin roof of the boathouse as Mara waited inside. "
                "Across the inlet, a single yellow lantern flickered twice before disappearing behind the reeds, while dark water lapped against the salt-scented pilings. "
                "She glanced down at the broken brass compass in her hand and stepped onto the wet planks. "
                "In the silence without a foghorn, startled gulls rose from the dock and flew upward into the mist."
            ),
            (
                "As rain drummed against the tin roof of the boathouse, Mara stood waiting by the water. "
                "Across the inlet, a solitary yellow lantern blinked twice and faded behind the reeds, accompanied by the rhythmic sound of dark waves hitting the weathered pilings. "
                "Holding the brass compass that had been broken since October, she stepped carefully onto the damp wooden planks. "
                "No horn broke the stillness, and only a flock of startled gulls ascended into the surrounding fog."
            ),
            (
                "Beneath a steady downpour on the boathouse's tin roof, Mara waited quietly near the shoreline. "
                "Across the inlet, the brief glow of a yellow lantern disappeared behind the tall reeds, leaving the dark water lapping against aged, salt-stained pilings. "
                "After checking her broken brass compass one last time, she moved onto the slick wooden planks. "
                "In the absence of any warning horn, startled gulls lifted from the dock and vanished into the dense fog."
            ),
            (
                "With rain echoing across the tin roof of the boathouse, Mara paused in anticipation before beginning her crossing. "
                "On the far side of the inlet, a lone yellow lantern signaled twice and faded behind the reeds, underscoring the quiet isolation of the dark, salt-scented water. "
                "Clutching a brass compass broken since October, she stepped onto the wet planks with quiet determination. "
                "Without the sound of a horn to guide her, only the sudden flight of gulls into the fog marked her departure."
            ),
            (
                "Against the backdrop of rain drumming steadily on the boathouse's tin roof, Mara waited at the edge of the quiet inlet, preparing for an uncertain crossing. "
                "In the distance, a solitary yellow lantern flickered briefly before vanishing behind the reeds, leaving the dark water and weathered pilings steeped in stillness. "
                "Glancing at the broken brass compass in her palm, she nevertheless stepped onto the damp planks, balancing caution with resolve. "
                "As no horn echoed through the mist, the upward flight of startled gulls into the fog captured the quiet tension of the moment."
            ),
        ],
        "sty": [
            (
                "Rain hammered the tin roof of the boathouse. Mara waited. "
                "Across the inlet, a single yellow lantern bobbed twice and vanished behind the reeds, leaving only the cold slap of dark water against pilings smelling of salt and old tar. "
                "She checked the brass compass in her palm—broken since October—and stepped onto the wet planks anyway. "
                "No horn sounded. Only gulls, startled from the pilings, wheeled upward into the fog."
            ),
            (
                "Rain hammered the boathouse's tin roof. Mara waited. "
                "Across the inlet, a single yellow lantern bobbed twice and vanished behind the reeds, leaving only the cold slap of dark water against pilings smelling of salt and old tar. "
                "She checked the brass compass in her palm—broken since October—and stepped onto the wet planks anyway. "
                "No horn sounded. Only startled gulls wheeled upward from the pilings into the fog."
            ),
            (
                "Rain hammered the boathouse's tin roof. Mara waited. "
                "Across the inlet, a single yellow lantern bobbed twice and vanished behind the reeds, leaving only the cold slap of dark water against pilings smelling of salt and tar. "
                "She checked the brass compass in her palm—broken since October—and stepped onto the wet planks anyway. "
                "No horn sounded. Only startled gulls wheeled up from the pilings into the fog."
            ),
            (
                "Rain hammered the tin roof of the boathouse. Mara waited. "
                "Across the inlet, a single yellow lantern bobbed twice and vanished behind the reeds, leaving only the cold slap of dark water against pilings smelling of salt and tar. "
                "She glanced at the brass compass in her palm—broken since October—and stepped onto the wet planks anyway. "
                "No horn sounded. Only startled gulls wheeled up from the pilings into the fog."
            ),
            (
                "Rain hammered the tin roof of the boathouse. Mara waited. "
                "Across the inlet, a single yellow lantern bobbed twice and vanished behind the reeds, leaving only the cold slap of dark water against pilings that smelled of salt and tar. "
                "She glanced at the brass compass in her palm—broken since October—and stepped onto the wet planks anyway. "
                "No horn sounded. Only startled gulls wheeled up from the pilings into the fog."
            ),
        ],
    },
    {
        "profile_id": "business",
        "profile_name": "Professional Business Communication",
        "r0": (
            "Please review the attached Q3 vendor renewal before Friday at 3:00 PM. "
            "Our current hosting tier costs $4,200 per month, and usage grew 18% this quarter. "
            "We have two options: lock in an annual commit for a 12% discount, or stay month-to-month while we benchmark alternatives. "
            "I recommend the month-to-month option for sixty days so finance can verify projected savings. "
            "Let me know if you need the raw invoice breakdown."
        ),
        "ord": [
            (
                "Please review the attached Q3 vendor renewal proposal prior to Friday at 3:00 PM. "
                "Our existing hosting tier currently costs $4,200 per month, following an 18% increase in usage this quarter. "
                "We can either commit to an annual plan for a 12% discount or remain month-to-month while evaluating alternative providers. "
                "I recommend staying month-to-month for sixty days so the finance team can validate projected savings. "
                "Please let me know if you would like the detailed invoice breakdown."
            ),
            (
                "Kindly review the attached Q3 vendor renewal documentation before Friday at 3:00 PM. "
                "With usage increasing by 18% this quarter, our current hosting tier remains at $4,200 per month. "
                "Two strategic paths are available: securing an annual commitment for a 12% discount or maintaining a month-to-month arrangement during vendor benchmarking. "
                "Maintaining the month-to-month option for sixty days is recommended to allow finance to verify projected cost savings. "
                "Please reach out if you require the underlying invoice breakdown."
            ),
            (
                "Thank you for reviewing the attached Q3 vendor renewal summary ahead of Friday at 3:00 PM. "
                "Following an 18% rise in quarterly usage, our current hosting expenditure stands at $4,200 per month. "
                "Management can evaluate two primary alternatives: entering an annual agreement to capture a 12% discount, or continuing month-to-month while benchmarking competing solutions. "
                "A sixty-day month-to-month extension is advisable to enable finance to confirm expected savings. "
                "Should additional detail be helpful, the full invoice breakdown is available upon request."
            ),
            (
                "To support our Q3 planning cycle, please review the attached vendor renewal overview by Friday at 3:00 PM. "
                "In light of an 18% quarterly increase in utilization, our current hosting tier reflects a monthly cost of $4,200. "
                "Decision-makers face a clear trade-off between locking in an annual commitment for a 12% discount and preserving month-to-month flexibility during competitive benchmarking. "
                "Continuing on a month-to-month basis for sixty days offers a prudent path for finance to validate projected savings. "
                "Please let us know if the itemized invoice breakdown would assist your review."
            ),
            (
                "As part of our ongoing Q3 operational governance, we invite you to review the attached vendor renewal analysis prior to Friday at 3:00 PM. "
                "Given an 18% expansion in quarterly usage, maintaining our current hosting tier at $4,200 per month warrants careful financial evaluation. "
                "Specifically, leadership can weigh the cost certainty of an annual commitment—which yields a 12% discount—against the strategic agility of a month-to-month arrangement while benchmarking alternatives. "
                "Adopting a sixty-day month-to-month bridge represents a balanced recommendation, empowering finance to rigorously verify projected savings before long-term lock-in. "
                "Please do not hesitate to request the comprehensive invoice breakdown to support your assessment."
            ),
        ],
        "sty": [
            (
                "Please review the attached Q3 vendor renewal by Friday at 3:00 PM. "
                "Our current hosting tier costs $4,200 per month, and usage grew 18% this quarter. "
                "We have two options: lock in an annual commit for a 12% discount, or stay month-to-month while we benchmark alternatives. "
                "I recommend the month-to-month option for 60 days so finance can verify projected savings. "
                "Let me know if you need the raw invoice breakdown."
            ),
            (
                "Please review the attached Q3 vendor renewal by Friday at 3:00 PM. "
                "Our current hosting tier costs $4,200 a month, and usage grew 18% this quarter. "
                "We have two options: lock in an annual commit for a 12% discount, or stay month-to-month while we benchmark alternatives. "
                "I recommend the month-to-month option for 60 days so finance can verify projected savings. "
                "Let me know if you need the raw invoice breakdown."
            ),
            (
                "Please review the attached Q3 vendor renewal before Friday at 3:00 PM. "
                "Our current hosting tier costs $4,200 a month, and usage grew 18% this quarter. "
                "We have two options: lock in an annual commit for a 12% discount, or stay month-to-month while we benchmark alternatives. "
                "I recommend staying month-to-month for 60 days so finance can verify projected savings. "
                "Let me know if you need the raw invoice breakdown."
            ),
            (
                "Please review the attached Q3 vendor renewal before Friday at 3:00 PM. "
                "Our current hosting tier costs $4,200 a month, and usage grew 18% this quarter. "
                "We have two options: lock in an annual commit for a 12% discount, or stay month-to-month while we benchmark alternatives. "
                "I recommend staying month-to-month for 60 days so finance can verify the projected savings. "
                "Let me know if you need the raw invoice breakdown."
            ),
            (
                "Please review the attached Q3 vendor renewal before Friday at 3:00 PM. "
                "Our current hosting tier costs $4,200 a month, while usage grew 18% this quarter. "
                "We have two options: lock in an annual commit for a 12% discount, or stay month-to-month while we benchmark alternatives. "
                "I recommend staying month-to-month for 60 days so finance can verify the projected savings. "
                "Let me know if you need the raw invoice breakdown."
            ),
        ],
    },
]


def _word_count(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text))


def main() -> None:
    samples: list[dict[str, object]] = []
    human_counts: Counter[str] = Counter()
    edited_counts: Counter[str] = Counter()
    bg_counts: Counter[str] = Counter()

    for prof in PROFILES:
        pid = str(prof["profile_id"])
        pname = str(prof["profile_name"])
        r0_text = str(prof["r0"])
        samples.append(
            {
                "sample_id": f"{pid}_r0_baseline",
                "profile_id": pid,
                "profile_name": pname,
                "round": 0,
                "condition": "baseline",
                "generation_method": "synthetic_research_stimulus",
                "source_attribution": "Synthetic Round 0 baseline authored for Linguistic Drift local benchmark (not authentic human writing)",
                "word_count": _word_count(r0_text),
                "synthetic": True,
                "text": r0_text,
            }
        )
        toks0 = re.findall(r"[a-z0-9]+", r0_text.lower())
        human_counts.update(toks0)
        bg_counts.update(toks0)

        for rnd_idx, txt in enumerate(prof["ord"], start=1):  # type: ignore[arg-type]
            samples.append(
                {
                    "sample_id": f"{pid}_r{rnd_idx}_ordinary",
                    "profile_id": pid,
                    "profile_name": pname,
                    "round": rnd_idx,
                    "condition": "ordinary_editing",
                    "generation_method": "synthetic_ordinary_editing_trajectory",
                    "source_attribution": "Synthetic multi-round ordinary editing stimulus (not output of a commercial LLM)",
                    "word_count": _word_count(txt),
                    "synthetic": True,
                    "text": txt,
                }
            )
            toks_e = re.findall(r"[a-z0-9]+", txt.lower())
            if rnd_idx >= 3:
                edited_counts.update(toks_e)
            bg_counts.update(toks_e)

        for rnd_idx, txt in enumerate(prof["sty"], start=1):  # type: ignore[arg-type]
            samples.append(
                {
                    "sample_id": f"{pid}_r{rnd_idx}_style_preserving",
                    "profile_id": pid,
                    "profile_name": pname,
                    "round": rnd_idx,
                    "condition": "style_preserving",
                    "generation_method": "synthetic_style_preserving_trajectory",
                    "source_attribution": "Synthetic multi-round style-preserving stimulus (not output of a commercial LLM)",
                    "word_count": _word_count(txt),
                    "synthetic": True,
                    "text": txt,
                }
            )
            bg_counts.update(re.findall(r"[a-z0-9]+", txt.lower()))

    (OUT_DIR / "writing_samples.json").write_text(
        json.dumps(samples, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    ref_tables = {
        "description": "Synthetic reference unigram frequency tables for Informative Dirichlet Log-Odds. Derived from the 8 synthetic baseline profiles vs. Rounds 3-5 ordinary editing stimuli. Not an AI authorship detector.",
        "human_baseline_unigrams": dict(human_counts),
        "edited_style_unigrams": dict(edited_counts),
        "background_prior_unigrams": dict(bg_counts),
    }
    (OUT_DIR / "reference_frequencies.json").write_text(
        json.dumps(ref_tables, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Wrote {len(samples)} samples and reference_frequencies.json")


if __name__ == "__main__":
    main()
