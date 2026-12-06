# PREREG.v2: lead K6CORE (charter v9 FOLLOW THE BREAKTHROUGH (c), applied to Q35 by ORDER v10), run 2026-12-01-2140

frozen: Tue Dec  1 23:39:17 UTC 2026 (date -u output; written after wave A returned and BEFORE any claim folder exists; PREREG.md is unchanged)
charter.md sha256 at freeze: 18b5f06745b2428b3f9fb4b65c45428da7820314634228fb1571563ef0a155ba

## Why a v2
PREREG.md section 2C named candidate class closures (K7, SYM7, SYM6) before any result. Wave A produced a different,
stronger class result at n = 6 (lens kernel7, cross-supported by lenses core-census and overlap7). This file
pre-registers it as a lead claim, as PREREG.md section 2C and charter rule (c) require, before its claim is built.

## 1. What is claimed (one statement)
Every complete 3-DSM-CYC instance of size 6 that contains a size-3 core has a weakly stable matching.
Definition used: an instance contains a size-3 core if there are 3 agents of each gender and, for each of these 9
agents, a prefix (top segment) of its preference list consisting only of these 9 agents, such that the incomplete-list
instance formed by these prefixes has no weakly stable matching (incomplete-list semantics of Lerner, arXiv
2107.10102v3, section 2). Weak stability as in the charter (a triple blocks if all three strictly prefer it).

## 2. Population
All complete instances with n = 6 (6 men, 6 women, 6 dogs, complete strict lists) that contain a size-3 core in the
sense above. No sampling, no cap.

## 3. How it is checked (all must hold)
1. Census: the reduced incomplete-list instances of size 3 (every list entry lies in some mutually acceptable family)
   with no weakly stable matching fall into exactly 3 isomorphism classes (relabelling within genders and gender
   rotation), with a certificate that no other class exists (an exhaustive enumeration or SAT enumeration whose final
   UNSAT is drat-trim verified), and a second, separately written check of the class count.
2. Coverage argument, written out: the reduction of a core to its reduced part, the irrelevant-edge sets allowed above
   the last reduced entry, and the cube family (per class, the maximal allowed sets) whose union contains every
   instance of the population after relabelling and gender rotation; the symmetry break among the non-core agents
   argued sound; plus a randomized cover self-test (positive and negative controls).
3. Every cube closed: the outer CNF ("transitive strict completions in the cube, plus one clause per listed matching
   saying some triple blocks it") is UNSAT and drat-trim says "s VERIFIED"; the CNF is regenerated from the cube and
   the matching list by code separate from the CEGAR code; a second encoder also gives UNSAT; every cut is argued sound
   (every counterexample blocks every perfect matching).
4. A breaker (kit step 5, fresh context) before the panel; then the three-skeptic panel (REPRODUCE, NOVELTY,
   CRITERION). NOVELTY compares with E. Lerner's unpublished two-disjoint-core statement as quoted in Atashbar
   (Hexagon 2612.00098, GitHub README v1.2) and searches for any published statement at n = 6.

## 4. Result type and status
A lead result about Q35, not a ladder rung (the Best rung's second clause needs ALL instances of size 6). If the panel
passes 3/3 with no downgrade trigger, the gate gives the kit's partial-confirmation status with the CRITERION scope
sentence; otherwise at most the promising level.
null_test: not needed because the claim is an exhaustive certified computation with exact deterministic checks; no statistic.
