# Blackbody responsive layout hotfix

Hosted run 141106829326: mobile embedded tab wait timed out; phone 120% Sandbox layout reported 292px display/control/container, no container overflow, but failed combined document overflow assertion. Exact offending descendant was not captured. Desktop/tablet results and prior physics checks are not changed by this patch.

Changes: constrain Sandbox nested flex/grid elements, wrap labels, compact phone slider rows, collapse optional presets in a native disclosure, and contain the narrow full-mode toolbar. Shared iframe sizing now measures natural flow with auto document height and observes frame intersection, body and main. No physics code changed. All 96 zoom cases now run independently and retain geometry, screenshots and errors on failure; embedded diagnostics also record frame geometry. Width/overflow gates are unchanged.

Local browser navigation is blocked by administrator policy. Hosted verification of the actual overflowing element, iframe fit and all 96 cases remains mandatory. The preset disclosure defaults closed at all widths; presets remain available. No deployment performed.
