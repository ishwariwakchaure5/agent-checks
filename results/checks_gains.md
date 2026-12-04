| detector | mode | system | F1 | flag_all F1 | gain [95% CI] | verdict | ms/trace |
| --- | --- | --- | --- | --- | --- | --- | --- |
| repetition | spec.step_repetition | AG2 | 0.407 | 0.201 | +0.206 [+0.039, +0.384] | gain | 0.7 |
| repetition | spec.step_repetition | ChatDev | 0.826 | 0.800 | +0.026 [-0.006, +0.057] | no gain | 10.5 |
| repetition | spec.step_repetition | Magentic | 0.862 | 0.718 | +0.144 [+0.059, +0.235] | gain | 8.4 |
| repetition | spec.step_repetition | MetaGPT | 0.670 | 0.635 | +0.035 [-0.049, +0.116] | no gain | 1.4 |
| keeps_going | spec.termination_unaware | AG2 | 0.489 | 0.120 | +0.369 [+0.168, +0.539] | gain | 0.8 |
| keeps_going | spec.termination_unaware | ChatDev | 0.725 | 0.725 | +0.000 [+0.000, +0.000] | no gain | 11.7 |
| keeps_going | spec.termination_unaware | Magentic | 0.586 | 0.474 | +0.112 [+0.021, +0.201] | gain | 7.8 |
| keeps_going | spec.termination_unaware | MetaGPT | 0.503 | 0.317 | +0.186 [+0.126, +0.239] | gain | 0.8 |
| assumes | align.no_clarification | AG2 | 0.364 | 0.162 | +0.202 [+0.039, +0.346] | gain | 0.4 |
| assumes | align.no_clarification | Magentic | 0.277 | 0.611 | -0.334 [-0.485, -0.171] | no gain | 0.7 |
| assumes | align.no_clarification | MetaGPT | 0.193 | 0.237 | -0.044 [-0.136, +0.043] | no gain | 0.2 |
| drift | align.derailment | AG2 | 0.159 | 0.125 | +0.034 [-0.023, +0.084] | no gain | 0.5 |
| drift | align.derailment | ChatDev | 0.354 | 0.622 | -0.267 [-0.398, -0.128] | no gain | 3.0 |
| drift | align.derailment | Magentic | 0.329 | 0.464 | -0.135 [-0.284, +0.019] | no gain | 0.7 |
| drift | align.derailment | MetaGPT | 0.400 | 0.272 | +0.128 [+0.005, +0.245] | gain | 0.3 |
| ignored_feedback | align.ignored_input | AG2 | 0.235 | 0.139 | +0.096 [-0.095, +0.282] | no gain | 0.6 |
| ignored_feedback | align.ignored_input | ChatDev | 0.330 | 0.415 | -0.085 [-0.213, +0.035] | no gain | 9.5 |
| ignored_feedback | align.ignored_input | Magentic | 0.441 | 0.366 | +0.074 [-0.083, +0.222] | no gain | 6.0 |
| ignored_feedback | align.ignored_input | MetaGPT | 0.239 | 0.610 | -0.370 [-0.470, -0.255] | no gain | 0.6 |
| gave_up | verify.premature_termination | AG2 | 0.303 | 0.120 | +0.183 [+0.045, +0.316] | gain | 0.4 |
| gave_up | verify.premature_termination | Magentic | 0.500 | 0.585 | -0.085 [-0.256, +0.077] | no gain | 0.7 |
| gave_up | verify.premature_termination | MetaGPT | 0.141 | 0.365 | -0.224 [-0.343, -0.098] | no gain | 0.2 |
| no_check_run | verify.code_3_2 | AG2 | 0.348 | 0.272 | +0.076 [+0.043, +0.107] | gain | 0.4 |
| no_check_run | verify.code_3_2 | ChatDev | 0.570 | 0.570 | +0.000 [+0.000, +0.000] | no gain | 3.0 |
| no_check_run | verify.code_3_2 | Magentic | 0.627 | 0.627 | +0.000 [+0.000, +0.000] | no gain | 1.0 |
| no_check_run | verify.code_3_2 | MetaGPT | 0.732 | 0.732 | +0.000 [+0.000, +0.000] | no gain | 0.2 |
| no_check_run | verify.code_3_3 | AG2 | 0.475 | 0.391 | +0.084 [+0.047, +0.117] | gain | 0.4 |
| no_check_run | verify.code_3_3 | ChatDev | 0.462 | 0.462 | +0.000 [+0.000, +0.000] | no gain | 3.0 |
| no_check_run | verify.code_3_3 | Magentic | 0.725 | 0.725 | +0.000 [+0.000, +0.000] | no gain | 0.8 |
| no_check_run | verify.code_3_3 | MetaGPT | 0.706 | 0.706 | +0.000 [+0.000, +0.000] | no gain | 0.2 |

gain is the detector's F1 minus flag_all's F1 on the same traces, with a paired bootstrap 95% interval. A gain needs at least +0.05 and an interval above zero. Cells with fewer than 20 positives are left out.
