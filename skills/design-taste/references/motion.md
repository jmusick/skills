# Motion

Motion is for the user, not for the page. The numbers here are defaults where the sources roughly agree; the project's own motion tokens and curves win, and the same motion done two ways in one project is a finding.

## Contents

1. Decide whether to animate
2. Easing
3. Duration
4. Recipes
5. Entrances and exits
6. Reduced motion
7. Performance

## 1. Decide whether to animate

**How often will the user see it?**

| How often | Decision |
| --- | --- |
| Hundreds of times a day (keyboard shortcuts, command palette, typing) | No animation. Ever. |
| Tens of times a day (hovers, list navigation, tab switches, row hovers) | None, or 150ms or less on `opacity` or `background-color` |
| Occasionally (menus, modals, drawers, toasts) | Standard animation |
| Rarely (first load, onboarding, success, empty states) | Room for one expressive moment |

**What is it for?** Feedback that the interface heard a press, a state change, spatial continuity (a toast leaves the way it came), explaining how something works, or softening an instant jump. If the only answer is "it looks nice" and the user sees it often, don't animate. Every animated change also leaves a static cue (a color, icon, or label); motion is never the only feedback.

## 2. Easing

Enter, exit, and anything else: a strong ease-out. Moving or morphing on screen: ease-in-out. Constant motion (marquee, progress): `linear`. The built-in CSS curves are too weak to feel intentional, so use a custom curve such as `cubic-bezier(0.23, 1, 0.32, 1)`, or the gentler `cubic-bezier(0.2, 0, 0, 1)`, and use one family everywhere.

**Never `ease-in` for UI.** It starts slowly, delaying movement at the exact moment the user is watching, so a menu with `ease-in` feels slower than the same duration with ease-out.

**Springs** suit drags, interruptible gestures, and things that should feel physical, since they keep their velocity when interrupted where CSS restarts. Bounce is 0 for ordinary UI; allow a little only for drag-to-dismiss or a playful brief. Never spring a color or opacity change.

## 3. Duration

Small things move fast and large ones take longer: about 150ms for press feedback and tooltips, 150 to 250ms for menus and dropdowns, up to about 450ms for modals, drawers, and sheets. Exits run shorter than their entrances. Marketing and explanatory sequences can be longer.

Once one tooltip is open, open neighboring tooltips instantly with no delay and no animation.

## 4. Recipes

**Press feedback.** Pressable elements scale to about `0.97` on `:active` over about 150ms with ease-out. Disabled elements never scale.

**Never animate from `scale(0)`.** Nothing in the world appears from nothing. Start near `0.95` with `opacity: 0`, closer to `1` for large surfaces such as modals.

**Origin-aware popovers.** Menus, popovers, and tooltips scale from their trigger, not their center (component libraries such as Radix and Base UI publish the origin as a CSS variable). Modals stay centered because they aren't anchored to anything.

**Transitions for interactive state, keyframes for one-off sequences.** A transition retargets when the user reverses mid-flight (opens, then quickly closes). A keyframe animation runs a fixed timeline and can't reverse smoothly.

**Icon swaps and in-place crossfades** (copy to copied, play to pause): crossfade with scale from about `0.25` to `1`, opacity `0` to `1`, and blur `4px` to `0`. The blur makes two objects read as one transformation.

**Skip animations on first render.** Default states shouldn't animate in on mount. Only intentional entrances (a staged hero) play on load.

## 5. Entrances and exits

- **One orchestrated moment** on a page (one load sequence or one reveal) lands better than effects scattered across every section.
- **Content is visible by default.** If the script fails or is slow, nothing stays hidden.
- **Stagger only infrequent entrances,** and only where order shows hierarchy: title, then text, then actions, about 100ms apart, each rising a little with opacity. Never stagger routine interactions.
- **Exits are shorter and smaller than entrances:** a small fixed offset, never the full height of the container. Slide fully out only when the destination means something (a drawer closing into its edge). Remove instantly when motion adds no information.

## 6. Reduced motion

Every movement has a `prefers-reduced-motion` path. Keep the content and the state change, drop the travel: prefer a short opacity crossfade over removing the element instantly. Autoplaying motion longer than 5 seconds next to other content needs a pause control, and decorative loops stop under reduced motion.

## 7. Performance

- Move and reveal things with `transform`, `opacity`, and `filter`; short color changes on hover are fine. Never animate `top`, `left`, `width`, or `height`.
- Name the properties: `transition: transform 200ms, opacity 200ms`. Never `transition: all`; it animates things you didn't mean to and costs performance.
- Add `will-change` only after you see first-frame stutter, and name the property. Never `will-change: all`.
- `scale()` scales children too. Scale a wrapper if the text inside shouldn't blur or grow.
