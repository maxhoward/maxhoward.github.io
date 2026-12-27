---------------------------- MODULE BoopPlay ----------------------------
(* The Play tab of boop.tool, abstracted to its control state.
   Board contents are left out; what matters here is who may act when, and what the
   background workers (Gray's search, thinking on your time, the analysis queue) do
   while the player taps.  Names follow the fields of class Play in boop.html.     *)
EXTENDS Naturals, FiniteSets

CONSTANTS MaxGames,   \* games started in one run (bounds the model)
          MaxPlies,   \* moves per game; a game may end from ply 2 on
          Place       \* rated placement games

Games == 1..MaxGames
VARIABLES
  mode,        \* "ranked" (adaptive) or "practice"
  gid,         \* this.gameId: the current game
  gen,         \* this.gen: bumped whenever the board is taken over (new game, undo, past game)
  plies,       \* this.plies / plyLog.length for the current game
  turn,        \* side to move: "you" or "gray"
  over,        \* the current game has a winner
  rated,       \* this.game.rated
  past,        \* the current board is a past game opened from Your games
  busy,        \* this.busy: a move is being made / Gray is thinking
  thinkGen,    \* gen of the outstanding request to Gray's worker (0 = none)
  ponder,      \* Ponder worker running (thinking on your time)
  asking,      \* "Leaving a rated game counts as a loss" is on screen
  queueOf,     \* game whose analysis jobs are in the Analyst queue (0 = none)
  analyzed,    \* [Games -> plies analyzed]
  final,       \* [Games -> plies when the game ended] (0 = not ended)
  results,     \* [Games -> times recordResult changed the rating]
  ratedOf,     \* [Games -> BOOLEAN]
  summary,     \* [Games -> plies in its saved summary] (0 = none)
  finalized,   \* games whose end-of-game work ran (summary, placement, deck)
  placeLeft, placed

vars == <<mode,gid,gen,plies,turn,over,rated,past,busy,thinkGen,ponder,asking,queueOf,
          analyzed,final,results,ratedOf,summary,finalized,placeLeft,placed>>

inProgress == rated /\ results[gid] = 0 /\ plies >= 2 /\ ~over

Init == /\ mode = "ranked" /\ gid = 1 /\ gen = 1 /\ plies = 0 /\ turn = "you" /\ over = FALSE
        /\ rated = TRUE /\ past = FALSE /\ busy = FALSE /\ thinkGen = 0 /\ ponder = FALSE
        /\ asking = FALSE /\ queueOf = 1
        /\ analyzed = [g \in Games |-> 0] /\ final = [g \in Games |-> 0]
        /\ results = [g \in Games |-> 0] /\ ratedOf = [g \in Games |-> g = 1]
        /\ summary = [g \in Games |-> 0] /\ finalized = {} /\ placeLeft = Place /\ placed = FALSE

\* recordResult: guarded by game.recorded
Record(g) == IF ratedOf[g] /\ results[g] = 0
             THEN /\ results' = [results EXCEPT ![g] = 1]
                  /\ placeLeft' = IF placed THEN placeLeft ELSE placeLeft - 1
             ELSE UNCHANGED <<results, placeLeft>>

\* newGame(): a fresh board; queued analysis is dropped (Analyst.clear); in Ranked, a
\* placement that ran out without its reveal is revealed now
Start(m, isPast) ==
  /\ gid < MaxGames
  /\ gid' = gid + 1 /\ gen' = gen + 1 /\ mode' = m
  /\ plies' = 0 /\ turn' = "you" /\ over' = FALSE
  /\ rated' = (m = "ranked" /\ ~isPast) /\ past' = isPast
  /\ ratedOf' = [ratedOf EXCEPT ![gid + 1] = (m = "ranked" /\ ~isPast)]
  /\ busy' = FALSE /\ ponder' = FALSE /\ asking' = FALSE
  /\ queueOf' = gid + 1
  /\ placed' = (placed \/ (m = "ranked" /\ ~isPast /\ placeLeft = 0))

\* the player asks for a new game, switches mode, or opens a past game
NewGame(m, isPast) ==
  /\ ~asking
  /\ IF inProgress
     THEN /\ asking' = TRUE
          /\ UNCHANGED <<mode,gid,gen,plies,turn,over,rated,past,busy,thinkGen,ponder,queueOf,
                         analyzed,final,results,ratedOf,summary,finalized,placeLeft,placed>>
     ELSE /\ Start(m, isPast)
          /\ UNCHANGED <<thinkGen,analyzed,final,results,summary,finalized,placeLeft>>

\* "Leave game": the loss is recorded, then a new game starts
ConfirmLeave(m) ==
  /\ asking
  /\ Record(gid)
  /\ Start(m, FALSE)
  /\ UNCHANGED <<thinkGen,analyzed,final,summary,finalized>>
CancelLeave == /\ asking /\ asking' = FALSE
               /\ UNCHANGED <<mode,gid,gen,plies,turn,over,rated,past,busy,thinkGen,ponder,queueOf,
                              analyzed,final,results,ratedOf,summary,finalized,placeLeft,placed>>

\* your move (the board stays tappable while the leave question is shown)
YouMove ==
  /\ ~past /\ ~over /\ turn = "you" /\ ~busy /\ plies < MaxPlies
  /\ plies' = plies + 1 /\ ponder' = FALSE
  /\ \/ /\ plies >= 1                                   \* you win
        /\ over' = TRUE /\ final' = [final EXCEPT ![gid] = plies + 1] /\ Record(gid)
        /\ UNCHANGED <<turn, busy, thinkGen>>
     \/ /\ turn' = "gray" /\ busy' = TRUE /\ thinkGen' = gen   \* Gray is asked to move
        /\ UNCHANGED <<over, final, results, placeLeft>>
  /\ UNCHANGED <<mode,gid,gen,rated,past,asking,queueOf,analyzed,ratedOf,summary,finalized,placed>>

\* Gray's worker answers; a reply for an earlier gen is ignored
GrayReply ==
  /\ thinkGen # 0
  /\ IF thinkGen = gen /\ busy
     THEN /\ plies' = plies + 1 /\ busy' = FALSE /\ thinkGen' = 0
          /\ \/ /\ plies + 1 >= 2 /\ over' = TRUE /\ final' = [final EXCEPT ![gid] = plies + 1]
                /\ Record(gid) /\ ponder' = FALSE /\ turn' = "gray"
             \/ /\ plies + 1 < MaxPlies /\ turn' = "you" /\ ponder' \in BOOLEAN   \* Hard/Expert may ponder
                /\ UNCHANGED <<over, final, results, placeLeft>>
     ELSE /\ thinkGen' = 0
          /\ UNCHANGED <<plies, busy, over, final, results, placeLeft, ponder, turn>>
  /\ UNCHANGED <<mode,gid,gen,rated,past,asking,queueOf,analyzed,ratedOf,summary,finalized,placed>>

PonderDone == /\ ponder /\ ponder' = FALSE
              /\ UNCHANGED <<mode,gid,gen,plies,turn,over,rated,past,busy,thinkGen,asking,queueOf,
                             analyzed,final,results,ratedOf,summary,finalized,placeLeft,placed>>

\* the Analyst analyzes one queued move of the current game, when Gray's worker and the
\* ponder worker are idle
Analyze ==
  /\ queueOf = gid /\ ~past /\ ~busy /\ ~ponder
  /\ analyzed[gid] < plies
  /\ analyzed' = [analyzed EXCEPT ![gid] = @ + 1]
  /\ UNCHANGED <<mode,gid,gen,plies,turn,over,rated,past,busy,thinkGen,ponder,asking,queueOf,
                 final,results,ratedOf,summary,finalized,placeLeft,placed>>

\* autoDeck(): once every move of the finished current game is analyzed: summary,
\* placement and the reveal, the clean-win bonus, My mistakes
Finalize ==
  /\ over /\ ~past /\ gid \notin finalized /\ analyzed[gid] = plies
  /\ finalized' = finalized \cup {gid}
  /\ summary' = IF summary[gid] = 0 THEN [summary EXCEPT ![gid] = plies] ELSE summary
  /\ placed' = (placed \/ (rated /\ placeLeft = 0))
  /\ UNCHANGED <<mode,gid,gen,plies,turn,over,rated,past,busy,thinkGen,ponder,asking,queueOf,
                 analyzed,final,results,ratedOf,placeLeft>>

\* undo() in Practice: back to your previous turn, also after the game has ended
Undo ==
  /\ mode = "practice" /\ ~past /\ ~busy /\ plies >= 2
  /\ gen' = gen + 1 /\ ponder' = FALSE
  /\ plies' = IF turn = "you" /\ ~over THEN plies - 2 ELSE plies - 1
  /\ turn' = "you" /\ over' = FALSE
  /\ analyzed' = [analyzed EXCEPT ![gid] = IF @ > plies' THEN plies' ELSE @]
  /\ final' = [final EXCEPT ![gid] = 0]
  /\ UNCHANGED <<mode,gid,rated,past,busy,thinkGen,asking,queueOf,results,ratedOf,summary,finalized,placeLeft,placed>>

Next == \/ \E m \in {"ranked","practice"}, p \in BOOLEAN : NewGame(m, p)
        \/ \E m \in {"ranked","practice"} : ConfirmLeave(m)
        \/ CancelLeave \/ YouMove \/ GrayReply \/ PonderDone \/ Analyze \/ Finalize \/ Undo

Spec == Init /\ [][Next]_vars

\* undo can repeat forever, so the model stops counting after a few board changes
Bounded == gen <= MaxGames + 3

----------------------------------------------------------------------------
\* The invariants the UI relies on without stating them

\* a rated game changes your rating at most once, and only a rated game does
RecordedOnce   == \A g \in Games : results[g] <= 1 /\ (results[g] = 1 => ratedOf[g])
\* while Gray is thinking, the pending request belongs to the board on screen
BusyIsCurrent  == busy => (thinkGen = gen /\ turn = "gray" /\ ~over)
\* thinking on your time only runs on your turn of a live game
PonderOnYourTurn == ponder => (turn = "you" /\ ~over /\ ~busy /\ ~past)
\* a rated game is never played while placement has run out without a reveal
NoPlacementLimbo == (rated /\ plies > 0 /\ ~over) => ~(placeLeft = 0 /\ ~placed)
\* every game against Gray that ended gets its end-of-game work, unless it is still on screen
NoLostGame     == \A g \in Games : (final[g] > 0 /\ g # gid) => g \in finalized
\* a saved summary describes how the game really ended
SummaryIsFinal == \A g \in Games : summary[g] > 0 => summary[g] = final[g]
\* the leave question is only shown for a rated game in progress
AskOnlyWhenRated == asking => rated
=============================================================================
