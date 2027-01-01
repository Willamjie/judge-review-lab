# Judge Review Lab

**[Junjie Wang](https://github.com/Willamjie)** · Algorithm Expert, Large Language Model Applications at Dingdong Maicai (Dingdong Fresh) · [jjwangqqw@gmail.com](mailto:jjwangqqw@gmail.com)

I study how to evaluate conversational AI when human review is limited. This small interactive experiment asks when replacing a language model judge would improve agreement with reviewers.

**[Open the interactive research homepage](https://willamjie.github.io/judge-review-lab/)**

## Try the experiment

Four fictional library questions have already been scored by two judges. For each answer, a reviewer checks fulfillment, factuality and tool use. Each field is a pass (1), a fail (0) or still unknown (?).

| Question topic | Old judge | New judge | Human review |
| --- | --- | --- | --- |
| Shelf location | 011 | 111 | 111 |
| Original language | 101 | 111 | 111 |
| Library branch | 111 | 110 | 110 |
| E-book edition | 011 | 111 | 1?1 |

A judge earns one exact match only when all three fields agree with the review. For the e-book example, the unknown field can make both judges wrong, even though they agree on it. With the initial labels, the new judge earns three or four more matches. Allowing one entire review to be incorrect widens the range to one through four.

Try changing the first review from 111 to 011. With one possible review error, the comparison becomes inconclusive. Turn off that allowance to see how much the conclusion depends on trusting those labels.

## Run locally

Open `index.html` directly in a browser. The Python implementation needs Python 3.9 or newer and only the standard library.

~~~sh
python3 judge_bounds.py
python3 -m unittest -v test_judge_bounds.py
~~~

~~~python
from judge_bounds import ROWS, bounds, decision

interval = bounds(ROWS, errors=1)
print(interval, decision(interval))  # (1, 4) adopt
~~~

## Interpreting the result

For each answer, enumerate the compatible three-bit reviews. Subtract the old judge's exact-match indicator from the new judge's. Add the minimum changes across answers for the lower endpoint, and the maximum changes for the upper endpoint. With one potential review error, find the largest effect of relaxing any single answer at each endpoint. The tests check the result against exhaustive enumeration.

- **Adopt** when the lower endpoint is positive.
- **Retain** when the upper endpoint is negative.
- **Defer** when the range includes zero.

The rule compares exact matches on a fixed set of answers. It does not estimate accuracy on future questions or rule out regressions on individual fields. All examples are invented. The demonstration needs no external service or model credentials and collects no reviews.
