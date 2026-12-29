# Precision Scorer

Keeps a preliminary score of precision shooting, alongside the range's manual scoring.

## Language

**Card**:
The physical paper target that is shot at.
_Avoid_: Sheet, paper

**Clean target**:
A **Card** with no **Holes**, as seen before the first **Shot** of a **Series**.
_Avoid_: Blank, new target

**Shot**:
One fired pellet. Scores are given per shot, in whole ring values.
_Avoid_: Hit, round

**Hole**:
A mark in the **Card** left by one or more **Shots**.
_Avoid_: Shot

**Series**:
The **Shots** taken on one **Card**, adding up to one total. It ends when the **Operator** says so.
_Avoid_: Session, string

**Competition mode**:
A **Series** that starts on a **Clean target** and is scored one **Shot** at a time.

**Operator**:
The person who runs the app during a **Series**.
_Avoid_: User

**Preliminary score**:
The score given by the app. The official score comes from manual scoring of the **Card**.
_Avoid_: Result, final score

**Confidence**:
How sure the app is of a **Shot**'s score. Every assigned score has one.
_Avoid_: Accuracy, probability

**Correction**:
An **Operator** adding, moving or deleting a **Shot**, always with a comment saying why.
_Avoid_: Edit, override

**Target ID**:
The number written by hand on a **Card**, such as "33-2". It tells the **Operator** which **Card** to check in person.
_Avoid_: Card number, label

**Flag**:
A sign that a **Shot** should be checked on the **Card** itself, always with a reason. A needless flag is better than a missed one.
_Avoid_: Warning, error

**Inner ten**:
A **Shot** that touches the innermost ring. It counts as 10 and is marked "X".
_Avoid_: Bullseye (that is the place on the **Card**)
