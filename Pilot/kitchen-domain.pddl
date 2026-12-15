; Kitchen domain
; A line that ends in a tag comment is one "piece of information" that a
; variant removes. Each such line holds exactly one condition, so deleting
; it leaves valid PDDL.
(define (domain kitchen)
  (:requirements :strips :typing)
  (:types tray tool - item
          drawer)

  (:predicates
    (hand-empty)
    (holding ?i - item)
    (on-counter ?i - item)
    (in-drawer ?i - item ?d - drawer)
    (in-oven ?t - tray)
    (oven-empty)
    (oven-open)
    (oven-on)
    (drawer-open ?d - drawer)
    (unlocked)
    (dough ?t - tray)
    (bread ?t - tray)
    (sliced ?t - tray)
    (window-open)
  )

  (:action turn-on-oven
    :parameters ()
    :effect (oven-on))

  (:action open-oven
    :parameters ()
    :effect (oven-open))

  (:action close-oven
    :parameters ()
    :effect (not (oven-open)))

  (:action press-button
    :parameters ()
    :effect (unlocked))

  (:action open-drawer
    :parameters (?d - drawer)
    :precondition (and
      (unlocked)                ; [S2]
    )
    :effect (drawer-open ?d))

  (:action close-drawer
    :parameters (?d - drawer)
    :effect (not (drawer-open ?d)))

  (:action take-from-counter
    :parameters (?i - item)
    :precondition (and
      (hand-empty)
      (on-counter ?i)
    )
    :effect (and (holding ?i) (not (hand-empty)) (not (on-counter ?i))))

  (:action put-on-counter
    :parameters (?i - item)
    :precondition (and
      (holding ?i)
    )
    :effect (and (on-counter ?i) (hand-empty) (not (holding ?i))))

  (:action take-from-drawer
    :parameters (?i - item ?d - drawer)
    :precondition (and
      (hand-empty)
      (in-drawer ?i ?d)
      (drawer-open ?d)
    )
    :effect (and (holding ?i) (not (hand-empty)) (not (in-drawer ?i ?d))))

  (:action put-in-drawer
    :parameters (?i - item ?d - drawer)
    :precondition (and
      (holding ?i)
      (drawer-open ?d)
    )
    :effect (and (in-drawer ?i ?d) (hand-empty) (not (holding ?i))))

  (:action take-from-oven
    :parameters (?t - tray)
    :precondition (and
      (hand-empty)
      (in-oven ?t)
      (oven-open)               ; [P1]
    )
    :effect (and (holding ?t) (not (hand-empty)) (not (in-oven ?t)) (oven-empty)))

  (:action put-in-oven
    :parameters (?t - tray)
    :precondition (and
      (holding ?t)
      (oven-empty)
      (oven-open)               ; [P1]
    )
    :effect (and (in-oven ?t) (hand-empty) (not (holding ?t)) (not (oven-empty))))

  (:action bake
    :parameters (?t - tray)
    :precondition (and
      (in-oven ?t)
      (oven-on)
      (dough ?t)
    )
    :effect (and (bread ?t) (not (dough ?t))))

  (:action slice
    :parameters (?t - tray ?k - tool)
    :precondition (and
      (bread ?t)
      (on-counter ?t)
      (holding ?k)              ; [P2]
    )
    :effect (sliced ?t))
)
