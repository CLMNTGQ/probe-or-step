# AIDR-0031 · Stop exploration studies when sensing cannot change reachable success

Controlled guides · movement claim stopped · First recorded 30 December 2026 · Reviewed 30 December 2026

## Context

A perfect reading can be useless when corrections miss the target. Giving perfect information to all launches can also erase a real tradeoff between sensors.

## Decision

Before fitting a policy, enumerate the successful corrections at each launch. Bound gross purchase value by optimal success with identity revealed at correction minus optimal free success. Check action coverage separately from sensor quality. Compare the order of the free and paid channels across conflicting launches and retain all free ties.

## Consequences and review

Stop the movement claim on the current nominal guides. Reopen only for an independently justified movement constraint, attainable outcomes, headroom above the fee on both goals and a prespecified comparison that can distinguish the channels. Keep the existing payment results and A1 separate.

## Evidence

[All-prior argument](../headroom23/README.md) · [Action capacity](../revision/menu-capacity.md) · [Earlier bounds](../revision/WINDOW.md) · [Tie rule](0030-retain-free-launch-ties.md)

Original records · [AIDR-0031](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0031-bound-sensing-before-changing-motion.md) · [AIDR-0019](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0019-bound-the-value-of-the-current-menu-before-further-training.md) · [AIDR-0028](https://github.com/CLMNTGQ/probe-or-step/blob/07e424f136c0280404a8012cb564728bc7473f19/AIDR/0028-bound-correction-capacity.md)
