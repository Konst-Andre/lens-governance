<!-- живе доки: рядок у reviews/INDEX.md; prune — з дерева через 30 днів (шлях@SHA) · audit · gpt-6.2-sol · high · 2026-12-31 · аудит kernel/cookbook/Lens_iOS_cookbook_1_platform.md:153-223 -->

**Предмет:** `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:153-223` · ізоляція ОС, shell ✓, тека /home/user/lens-governance · токенів 700752 · 232 с

## Прохід 1 — репо

### (a) Findings

| № | File:line | Exact quote | Defect and scenario | Evidence | Confidence | Action |
|---|---|---|---|---|---|---|
| A1 | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:176` | «Коли читати набік усе ж можна» | The branch depends on whether the current layout is readable. An agent fixing a clipped landscape form can follow the portrait-only trigger at line 155 and hide the entire app, even though the form could work sideways. The manifest recipe still directs readers to the CSS overlay. | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:46`, `:155`, `:159`; `kernel/Lens_NATIVE-1_brief.md:43`, `:75` | High | **rewrite** the branch selection before the CSS example. «Якщо конкретна дія справді потребує вертикального положення, обмежуй лише її. Для решти вміст і дії мають лишатися доступними набік. Якщо потрібна підказка, відкрий `<dialog>` із кнопкою «Лишити так» і пропусти CSS-заслінку нижче.» |
| A2 | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:176` | «Коли показувати, вирішує JS за тими самими межами» | Copying the CSS limits into JS and copying the cited implementation produce different results. With an installed touch phone, an 812×530 layout viewport, and no editing or other modal, the reference opens. The CSS height cap suppresses it. The reference also has an installed-mode gate. | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:158`; `svitlo-uz/site/public/releases/0.1.120/native-presentation.mjs:17–26`, `:51–53`, `:59–71` | High | **rewrite** «У Світлі УЗ вікно діє у встановленому застосунку на сенсорному iPhone. `mountNative` перевіряє фокус і відкриті вікна, а `isPhoneLandscape` бере ширину й висоту в'юпорта розкладки: ширина від 520 px, висота до 540 px і запас ширини понад 60 px. Сигнал горизонталі додатково дозволяє висоту до 620 px із запасом понад 90 px. Для іншого продукту звір межі на його пристроях.» |
| A3 | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:178` | «і гасне, коли ширина знову < 500 px» | Width alone can clear refusal during the same landscape session. Dismiss at 812×375, narrow the viewport to 490×300 while the orientation stays `90`, then restore 812×375. The reference prompts again without a return to portrait. | `svitlo-uz/site/public/releases/0.1.120/native-presentation.mjs:56–72`, `:127–131` | High for the logic; device reachability unverified | **rewrite** «Відмову тримай у пам'яті сторінки до підтвердженого повернення у вертикаль. Якщо орієнтація невідома, збережи відмову. Поріг `< 500 px` у Світлі УЗ — евристика для його встановленого застосунку.» |
| A4 | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:179` | «інше значення — як `90`» | Layout can qualify before the angle arrives. If the viewport goes landscape while the angle is still `0`, then the angle updates to `-90` while the dialog is open, the drawing keeps the initially chosen `-90deg` and animates in the wrong direction. The reference resynchronizes eligibility but reads the drawing angle only on open. | `svitlo-uz/site/public/releases/0.1.120/native-presentation.mjs:22–26`, `:37–42`, `:69–71`, `:127–131`; the lagging-input fixture is at `svitlo-uz/site/test/native-presentation.test.mjs:66–70` | High for the event sequence; phone behavior unverified | **rewrite** «Якщо кут ще невідомий або запізнюється, покажи нерухомий телефон вертикально. Коли надійний кут надійде, звір його перед запуском анімації, навіть якщо вікно вже відкрите.» |

### (b) External claims

| Claim | File:line | Source and date | Verdict |
|---|---|---|---|
| The web accessibility orientation criterion allows a single-orientation restriction only when that orientation is essential. | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:176` | Page date unavailable. [Orientation criterion](https://www.w3.org/WAI/WCAG22/Understanding/orientation.html) | не перевірено |
| Blocking content behind a rotate-device message can fail the orientation criterion. | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:176`, `:185` | Recipe cites 2026-12-31. Page date unavailable. [Failure technique F100](https://www.w3.org/WAI/WCAG21/Techniques/failures/F100) | не перевірено |
| Hiding the application root and displaying a fixed generated message on the body can leave the app hidden and the message visible after a dialog closes. | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:176` | Page dates unavailable. [CSS Display](https://www.w3.org/TR/css-display-3/), [CSS Pseudo-Elements](https://www.w3.org/TR/css-pseudo-4/) | не перевірено |
| A mobile on-screen keyboard can shrink the effective viewport enough to satisfy a landscape-shaped viewport test in portrait. | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:177` | Earlier recipe text records a read on 2026-10-01. Page date unavailable. [CSS orientation media feature](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/orientation) | не перевірено |
| A dialog’s native `close` event is dispatched after `close()` returns and does not itself distinguish user dismissal from programmatic closure. | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:178` | Page date unavailable. [HTML dialog closing algorithm](https://html.spec.whatwg.org/multipage/interactive-elements.html#close-the-dialog) | не перевірено |
| The target mobile browser’s legacy orientation API reports `90` with the top edge to the left and `-90` with it to the right. | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:179` | Page date unavailable. Browser simulation sets the values itself. [Legacy orientation API](https://developer.mozilla.org/en-US/docs/Web/API/Window/orientation) | не перевірено |
| A drop-shadow filter left a stationary rectangular artifact while its element rotated on an older phone. | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:180` | Local observation dated 2026-12-30 in `svitlo-uz/docs/shots/UI-6_kray/konst_fit_v26.md:62`. Independent source and page date unavailable. | не перевірено |
| CSS `width` can affect SVG rectangle geometry, which `getBBox()` reports. | `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:181` | Page dates unavailable. [SVG rectangle geometry](https://www.w3.org/TR/SVG2/shapes.html#RectElement), [SVG bounding boxes](https://www.w3.org/TR/SVG2/coords.html#BoundingBoxes) | не перевірено |

### (c) What the checks miss

| № | Check and exact quote | Fault | Why it passes | Case that catches it | Confidence |
|---|---|---|---|---|---|
| C1 | `svitlo-uz/tools/shots/turn.mjs:15` · «`map(e=>e.getAttribute('class')).join()`» | A classless rectangle collapses to zero width. | Its failed rectangle maps to `null`, and a one-element array containing `null` joins to the expected empty string at line 17. | Add a classless zero-width rectangle. Require a zero count of undersized rectangles and report each failure by index or selector. | High |
| C2 | `svitlo-uz/tools/shots/turn.mjs:15` · «`Math.sign(+m.split(',')[1])`» | The drawing ends upside down. | Replacing the final transform with `scale(-1)` gives a zero off-diagonal value, satisfying `lies:0` at line 20. Line 22 also omits the final-angle assertion for the other side. | From each starting side, assert an identity transform after the motion settles. | High |
| C3 | `svitlo-uz/tools/shots/turn.mjs:24` · «`await rotate(-90,1200)`» | Changing the angle from one landscape side to the other clears refusal. | Both dismissal cases reapply the same angle. The next opposite angle is reached through portrait at lines 25–27. | Dismiss at `-90`, switch directly to `90` with the same 812×375 viewport, and assert that the dialog stays closed. | High |
| C4 | `svitlo-uz/tools/shots/turn.mjs:27` · «`await rotate(90,2600)`» | Rapid return to landscape allows the old close to finish, then opens a fresh modal. | Removing the `is-closing` reopen branch at `svitlo-uz/site/public/releases/0.1.120/native-presentation.mjs:71` still lets the `open` attribute observer resync after the close at line 133. The check samples only the late result. | Return to landscape during closing. Assert that closing reverses and that no `close` event fires between the rebound and the settled open state. | High |
| C5 | `svitlo-uz/site/test/native-presentation.test.mjs:101` · «`q.cue.emit('cancel',escape)`» | Escape stops dismissing the real dialog. | Removing `close()` from the real `cancel` handler at `svitlo-uz/site/public/releases/0.1.120/window-motion.mjs:70` leaves the fixture’s separate handler at line 40 intact. The browser judge exercises the button and backdrop only. | Press Escape in the rendered dialog, assert closure, then resync in unchanged landscape and assert that it stays closed. | High |
| C6 | `svitlo-uz/site/test/native-presentation.test.mjs:84` · «`width:375,height:280,legacy:90,modern:'landscape-primary',editing:true`» | The app interrupts a focused editor in landscape. | Removing the editing guard at `svitlo-uz/site/public/releases/0.1.120/native-presentation.mjs:70` leaves the test’s 375 px viewport ineligible by width. The browser judge never focuses an editor before turning. | Start with a focused input and an otherwise eligible 812×375 viewport. Assert no prompt and retained focus, then blur and assert that the prompt can open. | High |
| C7 | `svitlo-uz/tools/shots/turn.mjs:9` · «`[[375,812],[320,568]]`» | The dialog width floor drifts from 520 to 500 px. | Landscape samples are 568 or 812 px wide. The narrow unit fixture is 375 px wide. Neither crosses the changed boundary. | For an otherwise eligible installed touch phone, assert closed at 519×320 and open at 520×320. | High |

### (d) Better solutions

| What | Benefit | Cost | Example read in this pass |
|---|---|---|---|
| Specify A23 as a transition table with independent inputs for viewport, orientation signal, focus, modal occupancy, dismissal, and closing state. Use the table for deterministic tests and the rendered dialog for browser events and animation. | Makes competing events explicit and lets a test vary one input at a time. | One short recipe table, fixture cases, and browser assertions for intermediate states. | `svitlo-uz/site/test/native-presentation.test.mjs:30–57` already injects a window implementation. `svitlo-uz/tools/shots/turn.mjs:13–27` drives the rendered dialog. |

### (ґ) Unverified and rejected candidates

- **Scope applied:** A23 only. The diff after `9938c300` changes lines 176–187. The older A23 text and other recipes served as context.
- **Layers and audit decisions:** Checked `CLAUDE.md`, the text block in `tools/claude-code/PROFILE.md`, and the decisions in `kernel/Lens_AUDIT.md`. No matching shared rule or A23 exception displaced these findings.
- **Rejected, keep the CSS ellipsis:** `reviews/INDEX.md:84` records the A23 exam decision that `…` is deliberate. The same entry accounts for the eight accepted items at line 187.
- **Rejected, the dialog branch still applies the old CSS:** Line 176 explicitly excludes the CSS example. A1 concerns how an agent selects the branch.
- **Rejected, every automatic close records refusal:** The reference calls `onLeave` synchronously before animated closure, while `ours` is set. `svitlo-uz/site/public/releases/0.1.120/native-presentation.mjs:57–58`, `:71–72`; `svitlo-uz/site/public/releases/0.1.120/window-motion.mjs:51–55`.
- **Rejected, the reference omits reduced motion:** A27 covers the general rule. The reference reads the preference and skips the phone transition. `kernel/cookbook/Lens_iOS_cookbook_1_platform.md:248–250`; `svitlo-uz/site/public/releases/0.1.120/native-presentation.mjs:33–42`; `svitlo-uz/site/public/releases/0.1.120/native-presentation.css:44`.
- **AirLens unavailable:** The checkout was absent. Verify `.turn`, the smoke cases, and decision Р-71 in that repository before applying F100 to the product.
- **Runtime and web verification pending:** The test gaps are from code reading. Verify the `--inject` replacement against a generated 0.1.120 bundle and run the cases in (c). A physical phone is needed to settle the angle signs and shadow artifact. No internet access was available. No files were changed.

Scope: /home/user/lens-governance/kernel/cookbook/Lens_iOS_cookbook_1_platform.md  
Target model: GPT-6 (Codex, assumed)

## Прохід 2 — світ (✓ 103 с)

| Claim | Source URL + page date | Verdict | What the text should say instead |
|---|---|---|---|
| A single-orientation restriction is allowed only when that orientation is essential. | [WCAG 2.2, SC 1.3.4](https://www.w3.org/TR/WCAG22/#orientation), 2024-12-12 | вірно | WCAG 2.2 SC 1.3.4 requires content to be viewable and operable in both portrait and landscape unless a specific orientation is essential. |
| Blocking content behind a rotate-device message can fail the orientation criterion. | [W3C failure technique F100](https://www.w3.org/WAI/WCAG22/Techniques/failures/F100), updated 2026-11-16 | вірно | A rotate-device prompt that blocks access to content or controls can fail SC 1.3.4 when the requested orientation is optional and no equivalent accessible alternative is available. |
| Hiding the app root and showing a fixed message on `body` can outlast dialog closure. | [CSS Display §2.5](https://www.w3.org/TR/css-display-3/#box-generation), 2026-06-05. [CSS Pseudo-Elements §4.1](https://www.w3.org/TR/css-pseudo-4/#generated-content), 2025-06-27. | вірно | If the CSS rules still match after the dialog closes, `display: none` keeps the app root hidden and the fixed `body::before` prompt can stay visible. The standards establish this possibility. The app’s actual behavior depends on its selectors and close handling. |
| An on-screen keyboard can make a portrait device pass a landscape-shaped viewport test. | [Media Queries Level 4](https://www.w3.org/TR/mediaqueries-4/#orientation), 2026-02-19. [Chrome viewport resize documentation](https://developer.chrome.com/blog/viewport-resize-behavior/), updated 2022-10-28. | вірно | CSS `orientation: landscape` matches when the layout viewport is wider than it is tall. A keyboard can trigger that match in portrait if the browser configuration resizes the layout viewport enough. Chrome on Android defaults to resizing the visual viewport alone. |
| The native dialog `close` event fires after `close()` returns and carries no dismissal reason. | [HTML dialog closing algorithm](https://html.spec.whatwg.org/multipage/interactive-elements.html#close-the-dialog), updated 2026-12-21 | вірно | When `close()` closes an open dialog, the browser queues the `close` event for later dispatch. User dismissal and programmatic closure use the same event, which has no reason field. |
| The target mobile browser reports legacy `window.orientation` values of `90` with the top edge left and `-90` with it right. | [WHATWG Compatibility Standard](https://compat.spec.whatwg.org/#dom-window-orientation), updated 2026-12-21. [Apple’s archived orientation documentation](https://developer.apple.com/library/archive/documentation/AppleApplications/Reference/SafariWebContent/HandlingEvents/HandlingEvents.html), updated 2016-12-12. | не перевірено | For a device whose natural orientation is portrait, the documented legacy convention is `90` for a left turn and `-90` for a right turn. The target browser and version are unspecified, and the simulation supplies its own values. |
| A drop-shadow filter left a stationary rectangular artifact while an element rotated on an older phone. | Related report: [WebKit bug 234639](https://bugs.webkit.org/show_bug.cgi?id=234639), filed 2021-12-23, describes a glitch during scaling. No public source verified the reported rotation artifact. | не перевірено | A local test on 2026-12-30 reported a stationary rectangular artifact while an element with `filter: drop-shadow()` rotated on an older phone. The observation still needs independent reproduction on the specific device and browser version. |
| CSS `width` can affect SVG rectangle geometry, which `getBBox()` reports. | [SVG 2 rectangle geometry](https://www.w3.org/TR/SVG2/shapes.html#RectElement) and [SVG graphics interface](https://www.w3.org/TR/SVG2/types.html#InterfaceSVGGraphicsElement), both from the 2026-10-06 snapshot. | вірно | On an SVG `<rect>`, the used CSS `width` sets the rectangle’s geometric width. `getBBox()` reports the resulting bounds in the element’s user coordinate system. |

### Better solutions

1. **Keep the app usable in both orientations.** Reflow controls with width-based Grid or Flexbox breakpoints and keep any rotation hint nonblocking. If a feature genuinely needs the screen orientation, read `screen.orientation` where supported. [W3C reflow technique C32](https://www.w3.org/WAI/WCAG22/Techniques/css/C32) · [Screen Orientation API](https://www.w3.org/TR/screen-orientation/)
2. **Give dialog state one owner.** Use the native modal lifecycle for focus and background interaction. Use `close` for shared cleanup and record the initiating action explicitly if application behavior depends on the reason. [HTML Standard on dialogs](https://html.spec.whatwg.org/multipage/interactive-elements.html#the-dialog-element)
3. **Simplify the shadow on the rotating element.** If a box-shaped shadow fits the design, use `box-shadow`. If the shadow needs to follow the silhouette, test `drop-shadow()` on the affected phone and use a shadow-free fallback if the artifact reproduces. [CSS box shadows](https://www.w3.org/TR/css-backgrounds-3/#box-shadow) · [CSS `drop-shadow()`](https://www.w3.org/TR/filter-effects-1/#funcdef-filter-drop-shadow)

## ВИРОКИ агента (Світло УЗ S26, 31.12.2026)

| № | прийнято / відхилено | чому (чим перевірив) |
|---|---|---|
| A1 | прийнято | вибір «заслінка чи вікно» — тепер перший рядок `A23` |
| A2 | прийнято | збіг із Sonnet; межі коду вписано (`native-presentation.mjs`, `isPhoneLandscape`) |
| A3 | відхилено | телефон сторч завжди ≤ 440 px, набік ≥ 568: ширина 490 на лежачому iPhone недосяжна; у рецепті сказано, чому 500 |
| A4 | прийнято | збіг із Sonnet; вада справжня — `svitlo-uz` 0.1.122, `aim()`; `turn.mjs` на 0.1.121 червоний |
| C1 | прийнято | `turn.mjs`: деталь без класу друкується «без класу» |
| C2 | прийнято | `turn.mjs`: перевернутий телефон — «догори дном» |
| C3 | прийнято | `turn.mjs`: «перекинув на інший бік» |
| C4 | відхилено | різниця лише в тому, чи встигло вікно зникнути; людина бачить те саме, а проміжний стан судить кліп |
| C5 | прийнято | `turn.mjs`: Escape |
| C6 | прийнято | `turn.mjs`: фокус у полі |
| C7 | прийнято | `turn.mjs`: 519 і 520 px |
| d | відхилено | таблиця переходів — рецепт довший, а випадки вже стоять у детекторі |

Sonnet 5.6 medium (того ж дня, 4 знахідки, 5 сліпих зон): усе прийнято, збіг із Sol — межі, кут, Escape, фокус, 520 px; своє — «познач своє закриття, не відмову» і межа твердження про F100.
