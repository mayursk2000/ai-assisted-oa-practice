#Task: Design an algorithm to return the k highest-ranked items as accurately as possible while minimizing comparator calls. Discuss whether exact recovery can be guaranteed.

#let me take n < 10^4
def noisy_top_k(items, k, compare):
    if k <=0 or k > len(items):
        raise ValueError("k not within bounds")

    # I am thinking of a comparator score kind of approach comparing all pairs, reduces effects of error comparisons

    # [A,B,C,D]
    #k = 2

    #(A,B) SCORE IT, THEN A,C SCORE, THEN A,D 
    #finish all iters and store scores, then sort and top k

    #all sort algos have transitive property for comparisons which is violated here


    wins  = [0] * len(items)

    for i in range(len(items)):
        for j in range(i+1, len(items)):
            res = compare(items[i], items[j])
            if res == 1:
                wins[i] += 1
            else:
                wins[j] += 1

    order = sorted(items, key = lambda x: wins[items.index(x)], reverse=True)

    return order[:k]

#1. repeating a comparison gives the same o/p. a wrong o/p can be repeated resulting in no meaningful score
#2. ordinary sorting relies on transitive property ( if a> b and b > c, then a>c) - this is violated here
#3. not sure by what is adverserial. does it mean the errors are not guaranteed ?
#4. top k , precision and recall scores compared to actual top k
#5. extra assumption - no cyclical results when comparions are done