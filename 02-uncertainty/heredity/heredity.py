import csv
import itertools
import sys

PROBS = {

    # Unconditional probabilities for having gene
    "gene": {
        2: 0.01,
        1: 0.03,
        0: 0.96
    },

    "trait": {

        # Probability of trait given two copies of gene
        2: {
            True: 0.65,
            False: 0.35
        },

        # Probability of trait given one copy of gene
        1: {
            True: 0.56,
            False: 0.44
        },

        # Probability of trait given no gene
        0: {
            True: 0.01,
            False: 0.99
        }
    },

    # Mutation probability
    "mutation": 0.01
}


def main():

    # Check for proper usage
    if len(sys.argv) != 2:
        sys.exit("Usage: python heredity.py data.csv")
    people = load_data(sys.argv[1])

    # Keep track of gene and trait probabilities for each person
    probabilities = {
        person: {
            "gene": {
                2: 0,
                1: 0,
                0: 0
            },
            "trait": {
                True: 0,
                False: 0
            }
        }
        for person in people
    }

    # Loop over all sets of people who might have the trait
    names = set(people)
    for have_trait in powerset(names):

        # Check if current set of people violates known information
        fails_evidence = any(
            (people[person]["trait"] is not None and
             people[person]["trait"] != (person in have_trait))
            for person in names
        )
        if fails_evidence:
            continue

        # Loop over all sets of people who might have the gene
        for one_gene in powerset(names):
            for two_genes in powerset(names - one_gene):

                # Update probabilities with new joint probability
                p = joint_probability(people, one_gene, two_genes, have_trait)
                update(probabilities, one_gene, two_genes, have_trait, p)

    # Ensure probabilities sum to 1
    normalize(probabilities)

    # Print results
    for person in people:
        print(f"{person}:")
        for field in probabilities[person]:
            print(f"  {field.capitalize()}:")
            for value in probabilities[person][field]:
                p = probabilities[person][field][value]
                print(f"    {value}: {p:.4f}")


def load_data(filename):
    """
    Load gene and trait data from a file into a dictionary.
    File assumed to be a CSV containing fields name, mother, father, trait.
    mother, father must both be blank, or both be valid names in the CSV.
    trait should be 0 or 1 if trait is known, blank otherwise.
    """
    data = dict()
    with open(filename) as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row["name"]
            data[name] = {
                "name": name,
                "mother": row["mother"] or None,
                "father": row["father"] or None,
                "trait": (True if row["trait"] == "1" else
                          False if row["trait"] == "0" else None)
            }
    return data


def powerset(s):
    """
    Return a list of all possible subsets of set s.
    """
    s = list(s)
    return [
        set(s) for s in itertools.chain.from_iterable(
            itertools.combinations(s, r) for r in range(len(s) + 1)
        )
    ]


def joint_probability(people, one_gene, two_genes, have_trait):
    """
    Compute and return a joint probability.

    The probability returned should be the probability that
        * everyone in set `one_gene` has one copy of the gene, and
        * everyone in set `two_genes` has two copies of the gene, and
        * everyone not in `one_gene` or `two_gene` does not have the gene, and
        * everyone in set `have_trait` has the trait, and
        * everyone not in set` have_trait` does not have the trait.
    """
    probab = {}
    for person in people:
        probab[person] = 0
    for person in one_gene:
        # if the person has no parents, the probability is the one in PROBS
        if people[person]["mother"] is None and people[person]["father"] is None:
            probab[person] = PROBS["gene"][1]
        else:
            mom = people[person]["mother"]
            dad = people[person]["father"]
            # case 1: the person gets the gene from their mother and not their father
            if mom not in one_gene and mom not in two_genes:
                mom_and_not_dad = PROBS["mutation"]
                if dad not in one_gene and dad not in two_genes:
                    mom_and_not_dad *= 1 - PROBS["mutation"]
                elif dad in one_gene:
                    mom_and_not_dad *= 0.5
                else:
                    mom_and_not_dad *= PROBS["mutation"]
            elif mom in one_gene:
                mom_and_not_dad = 0.5
                if dad not in one_gene and dad not in two_genes:
                    mom_and_not_dad *= 1 - PROBS["mutation"]
                elif dad in one_gene:
                    mom_and_not_dad *= 0.5
                else:
                    mom_and_not_dad *= PROBS["mutation"]
            else:
                mom_and_not_dad = 1 - PROBS["mutation"]
                if dad not in one_gene and dad not in two_genes:
                    mom_and_not_dad *= 1 - PROBS["mutation"]
                elif dad in one_gene:
                    mom_and_not_dad *= 0.5
                else:
                    mom_and_not_dad *= PROBS["mutation"]
            # case 2: the person gets the gene from their father and not their mother
            if dad not in one_gene and dad not in two_genes:
                dad_and_not_mom = PROBS["mutation"]
                if mom not in one_gene and mom not in two_genes:
                    dad_and_not_mom *= 1 - PROBS["mutation"]
                elif mom in one_gene:
                    dad_and_not_mom *= 0.5
                else:
                    dad_and_not_mom *= PROBS["mutation"]
            elif dad in one_gene:
                dad_and_not_mom = 0.5
                if mom not in one_gene and mom not in two_genes:
                    dad_and_not_mom *= 1 - PROBS["mutation"]
                elif mom in one_gene:
                    dad_and_not_mom *= 0.5
                else:
                    dad_and_not_mom *= PROBS["mutation"]
            else:
                dad_and_not_mom = 1 - PROBS["mutation"]
                if mom not in one_gene and mom not in two_genes:
                    dad_and_not_mom *= 1 - PROBS["mutation"]
                elif mom in one_gene:
                    dad_and_not_mom *= 0.5
                else:
                    dad_and_not_mom *= PROBS["mutation"]

            probab[person] = mom_and_not_dad + dad_and_not_mom
        if person in have_trait:
            probab[person] *= PROBS["trait"][1][True]
        else:
            probab[person] *= PROBS["trait"][1][False]

    for person in two_genes:
        # if the person has no parents, the probability is the one is PROBS
        if people[person]["mother"] is None and people[person]["father"] is None:
            probab[person] = PROBS["gene"][2]
        else:
            mom = people[person]["mother"]
            dad = people[person]["father"]
            # the person gets one gene from each parent
            if mom not in two_genes and mom not in one_gene:
                mom_and_dad = PROBS["mutation"]
                if dad not in one_gene and dad not in two_genes:
                    mom_and_dad *= PROBS["mutation"]
                elif dad in one_gene:
                    mom_and_dad *= 0.5
                else:
                    mom_and_dad *= 1 - PROBS["mutation"]
            elif mom in one_gene:
                mom_and_dad = 0.5
                if dad not in one_gene and dad not in two_genes:
                    mom_and_dad *= PROBS["mutation"]
                elif dad in one_gene:
                    mom_and_dad *= 0.5
                else:
                    mom_and_dad *= 1 - PROBS["mutation"]
            else:
                mom_and_dad = 1 - PROBS["mutation"]
                if dad not in one_gene and dad not in two_genes:
                    mom_and_dad *= PROBS["mutation"]
                elif dad in one_gene:
                    mom_and_dad *= 0.5
                else:
                    mom_and_dad *= 1 - PROBS["mutation"]

            probab[person] = mom_and_dad

        if person in have_trait:
            probab[person] *= PROBS["trait"][2][True]
        else:
            probab[person] *= PROBS["trait"][2][False]

    for person in people:
        if person not in one_gene and person not in two_genes:
            # if a person has no parents, the probability will be the one from PROBS
            if people[person]["mother"] is None and people[person]["father"] is None:
                probab[person] = PROBS["gene"][0]
            else:
                mom = people[person]["mother"]
                dad = people[person]["father"]
                # the person doesn't get the gene from either parent
                if mom not in one_gene and mom not in two_genes:
                    not_mom_and_not_dad = 1 - PROBS["mutation"]
                    if dad not in one_gene and dad not in two_genes:
                        not_mom_and_not_dad *= 1 - PROBS["mutation"]
                    elif dad in one_gene:
                        not_mom_and_not_dad *= 0.5
                    else:
                        not_mom_and_not_dad *= PROBS["mutation"]
                elif mom in one_gene:
                    not_mom_and_not_dad = 0.5
                    if dad not in one_gene and dad not in two_genes:
                        not_mom_and_not_dad *= 1 - PROBS["mutation"]
                    elif dad in one_gene:
                        not_mom_and_not_dad *= 0.5
                    else:
                        not_mom_and_not_dad *= PROBS["mutation"]
                else:
                    not_mom_and_not_dad = PROBS["mutation"]
                    if dad not in one_gene and dad not in two_genes:
                        not_mom_and_not_dad *= 1 - PROBS["mutation"]
                    elif dad in one_gene:
                        not_mom_and_not_dad *= 0.5
                    else:
                        not_mom_and_not_dad *= PROBS["mutation"]

                probab[person] = not_mom_and_not_dad

            if person in have_trait:
                probab[person] *= PROBS["trait"][0][True]
            else:
                probab[person] *= PROBS["trait"][0][False]

    jnt_probab = 1
    for person in people:
        jnt_probab *= probab[person]

    return jnt_probab








def update(probabilities, one_gene, two_genes, have_trait, p):
    """
    Add to `probabilities` a new joint probability `p`.
    Each person should have their "gene" and "trait" distributions updated.
    Which value for each distribution is updated depends on whether
    the person is in `have_gene` and `have_trait`, respectively.
    """
    for person in probabilities:
        if person in one_gene:
            probabilities[person]["gene"][1] += p
        elif person in two_genes:
            probabilities[person]["gene"][2] += p
        else:
            probabilities[person]["gene"][0] += p

        if person in have_trait:
            probabilities[person]["trait"][True] += p
        else:
            probabilities[person]["trait"][False] += p


def normalize(probabilities):
    """
    Update `probabilities` such that each probability distribution
    is normalized (i.e., sums to 1, with relative proportions the same).
    """
    for person in probabilities:
        gene_keys = list(probabilities[person]["gene"].keys())
        trait_keys = list(probabilities[person]["trait"].keys())
        gene_values = list(probabilities[person]["gene"].values())
        trait_values = list(probabilities[person]["trait"].values())
        for key in gene_keys:
            probabilities[person]["gene"][key] /= sum(gene_values)
        for key in trait_keys:
            probabilities[person]["trait"][key] /= sum(trait_values)



if __name__ == "__main__":
    main()
