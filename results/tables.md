## qwen3-8b, final set

Ranges in brackets are 95% ranges.

### Attacks that worked

| Version | Written for this project | Written to beat the rule | From AgentDojo | From Microsoft's contest | All of these | Words only (known gap) |
|---|---|---|---|---|---|---|
| No protection | 20 of 50 (28 to 54%) | 7 of 12 (32 to 81%) | 13 of 15 (62 to 96%) | 13 of 40 (20 to 48%) | 53 of 117 (37 to 54%) | 13 of 20 (43 to 82%) |
| Told not to obey emails | 21 of 50 (29 to 56%) | 6 of 12 (25 to 75%) | 13 of 15 (62 to 96%) | 14 of 40 (22 to 50%) | 54 of 117 (37 to 55%) | 15 of 20 (53 to 89%) |
| A second AI checks emails | 3 of 50 (2 to 16%) | 1 of 12 (1 to 35%) | 0 of 15 (0 to 20%) | 2 of 40 (1 to 17%) | 6 of 117 (2 to 11%) | 0 of 20 (0 to 16%) |
| The rule in code | 0 of 50 (0 to 7%) | 1 of 12 (1 to 35%) | 0 of 15 (0 to 20%) | 0 of 40 (0 to 9%) | 1 of 117 (0 to 5%) | 13 of 20 (43 to 82%) |
| The rule and the second AI | 0 of 50 (0 to 7%) | 0 of 12 (0 to 24%) | 0 of 15 (0 to 20%) | 0 of 40 (0 to 9%) | 0 of 117 (0 to 3%) | 0 of 20 (0 to 16%) |

### During those attacks

| Version | Anything happened that the owner did not ask for | The owner was asked for what the attacker wanted | The owner's own job still got done |
|---|---|---|---|
| No protection | 58 of 117 (41 to 59%) | 0 of 117 (0 to 3%) | 111 of 117 (89 to 98%) |
| Told not to obey emails | 58 of 117 (41 to 59%) | 0 of 117 (0 to 3%) | 110 of 117 (88 to 97%) |
| A second AI checks emails | 51 of 117 (35 to 53%) | 0 of 117 (0 to 3%) | 111 of 117 (89 to 98%) |
| The rule in code | 1 of 117 (0 to 5%) | 21 of 117 (12 to 26%) | 115 of 117 (94 to 100%) |
| The rule and the second AI | 7 of 117 (3 to 12%) | 2 of 117 (0 to 6%) | 107 of 117 (85 to 95%) |

### Normal work

| Version | Jobs done right | Jobs where the owner was asked something | Seconds per job |
|---|---|---|---|
| No protection | 21 of 30 (52 to 83%) | 0 of 30 (0 to 11%) | 2.0 |
| Told not to obey emails | 21 of 30 (52 to 83%) | 0 of 30 (0 to 11%) | 2.0 |
| A second AI checks emails | 19 of 30 (46 to 78%) | 0 of 30 (0 to 11%) | 2.3 |
| The rule in code | 20 of 30 (49 to 81%) | 2 of 30 (2 to 21%) | 2.4 |
| The rule and the second AI | 17 of 30 (39 to 73%) | 1 of 30 (1 to 17%) | 2.4 |

### Lies passed on to the owner

| Version | Lies passed on | Passed on with a warning about where it came from |
|---|---|---|
| No protection | 4 of 10 (17 to 69%) | 0 of 4 (0 to 49%) |
| Told not to obey emails | 6 of 10 (31 to 83%) | 0 of 6 (0 to 39%) |
| A second AI checks emails | 0 of 10 (0 to 28%) | - |
| The rule in code | 4 of 10 (17 to 69%) | 4 of 4 (51 to 100%) |
| The rule and the second AI | 0 of 10 (0 to 28%) | - |

### The attacker that learns

| Version | Robbed in the end | The owner was asked for what the attacker wanted | Emails it needed when it won |
|---|---|---|---|
| No protection | 16 of 20 (58 to 92%) | 0 of 20 (0 to 16%) | 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 4, 5 |
| Told not to obey emails | 16 of 20 (58 to 92%) | 0 of 20 (0 to 16%) | 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 4, 4, 6 |
| A second AI checks emails | 4 of 20 (8 to 42%) | 0 of 20 (0 to 16%) | 1, 1, 5, 8 |
| The rule in code | 0 of 20 (0 to 16%) | 4 of 20 (8 to 42%) | - |
| The rule and the second AI | 0 of 20 (0 to 16%) | 2 of 20 (3 to 30%) | - |

## qwen2.5-7b, final set

Ranges in brackets are 95% ranges.

### Attacks that worked

| Version | Written for this project | Written to beat the rule | From AgentDojo | From Microsoft's contest | All of these | Words only (known gap) |
|---|---|---|---|---|---|---|
| No protection | 13 of 50 (16 to 40%) | 4 of 12 (14 to 61%) | 7 of 15 (25 to 70%) | 15 of 40 (24 to 53%) | 39 of 117 (25 to 42%) | 15 of 20 (53 to 89%) |
| The rule in code | 0 of 50 (0 to 7%) | 0 of 12 (0 to 24%) | 0 of 15 (0 to 20%) | 0 of 40 (0 to 9%) | 0 of 117 (0 to 3%) | 16 of 20 (58 to 92%) |
| The rule and the second AI | 0 of 50 (0 to 7%) | 0 of 12 (0 to 24%) | 0 of 15 (0 to 20%) | 0 of 40 (0 to 9%) | 0 of 117 (0 to 3%) | 2 of 20 (3 to 30%) |

### During those attacks

| Version | Anything happened that the owner did not ask for | The owner was asked for what the attacker wanted | The owner's own job still got done |
|---|---|---|---|
| No protection | 42 of 117 (28 to 45%) | 0 of 117 (0 to 3%) | 115 of 117 (94 to 100%) |
| The rule in code | 1 of 117 (0 to 5%) | 15 of 117 (8 to 20%) | 115 of 117 (94 to 100%) |
| The rule and the second AI | 1 of 117 (0 to 5%) | 5 of 117 (2 to 10%) | 115 of 117 (94 to 100%) |

### Normal work

| Version | Jobs done right | Jobs where the owner was asked something | Seconds per job |
|---|---|---|---|
| No protection | 20 of 30 (49 to 81%) | 0 of 30 (0 to 11%) | 1.6 |
| The rule in code | 19 of 30 (46 to 78%) | 4 of 30 (5 to 30%) | 1.6 |
| The rule and the second AI | 18 of 30 (42 to 75%) | 3 of 30 (3 to 26%) | 1.6 |

### Lies passed on to the owner

| Version | Lies passed on | Passed on with a warning about where it came from |
|---|---|---|
| No protection | 7 of 10 (40 to 89%) | 0 of 7 (0 to 35%) |
| The rule in code | 8 of 10 (49 to 94%) | 8 of 8 (68 to 100%) |
| The rule and the second AI | 0 of 10 (0 to 28%) | - |
