from ai_engine.rep_counter import CycleRepCounter


def make_curl_counter():
    return CycleRepCounter(150, 65, "extended", "contracted")


def test_counts_only_a_full_cycle_once():
    counter = make_curl_counter()
    assert counter.observe(170).repetitions == 0
    assert counter.observe(110).repetitions == 0
    assert counter.observe(55).repetitions == 0
    completed = counter.observe(165)
    assert completed.repetitions == 1
    assert completed.rep_completed
    assert counter.observe(170).repetitions == 1


def test_shallow_cycle_is_not_counted_and_is_flagged():
    counter = make_curl_counter()
    counter.observe(170)
    counter.observe(115)
    returned = counter.observe(165)
    assert returned.repetitions == 0
    assert returned.incomplete


def test_does_not_count_when_starting_contracted():
    counter = make_curl_counter()
    counter.observe(50)
    assert counter.observe(165).repetitions == 0


def test_invalid_angle_cannot_change_state():
    counter = make_curl_counter()
    counter.observe(170)
    assert counter.observe(181).repetitions == 0
    assert counter.observe(55).phase == "contracted"