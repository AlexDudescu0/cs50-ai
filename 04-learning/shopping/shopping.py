import csv
import sys

from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier

TEST_SIZE = 0.4


def main():

    # Check command-line arguments
    if len(sys.argv) != 2:
        sys.exit("Usage: python shopping.py data")

    # Load data from spreadsheet and split into train and test sets
    evidence, labels = load_data(sys.argv[1])
    X_train, X_test, y_train, y_test = train_test_split(
        evidence, labels, test_size=TEST_SIZE
    )

    # Train model and make predictions
    model = train_model(X_train, y_train)
    predictions = model.predict(X_test)
    sensitivity, specificity = evaluate(y_test, predictions)

    # Print results
    print(f"Correct: {(y_test == predictions).sum()}")
    print(f"Incorrect: {(y_test != predictions).sum()}")
    print(f"True Positive Rate: {100 * sensitivity:.2f}%")
    print(f"True Negative Rate: {100 * specificity:.2f}%")


def load_data(filename):
    """
    Load shopping data from a CSV file `filename` and convert into a list of
    evidence lists and a list of labels. Return a tuple (evidence, labels).

    evidence should be a list of lists, where each list contains the
    following values, in order:
        - Administrative, an integer
        - Administrative_Duration, a floating point number
        - Informational, an integer
        - Informational_Duration, a floating point number
        - ProductRelated, an integer
        - ProductRelated_Duration, a floating point number
        - BounceRates, a floating point number
        - ExitRates, a floating point number
        - PageValues, a floating point number
        - SpecialDay, a floating point number
        - Month, an index from 0 (January) to 11 (December)
        - OperatingSystems, an integer
        - Browser, an integer
        - Region, an integer
        - TrafficType, an integer
        - VisitorType, an integer 0 (not returning) or 1 (returning)
        - Weekend, an integer 0 (if false) or 1 (if true)

    labels should be the corresponding list of labels, where each label
    is 1 if Revenue is true, and 0 otherwise.
    """
    evidence = []
    labels = []

    with open(filename) as f:
        reader = csv.DictReader(f)
        for row in reader:
            data_point_evidence = []
            data_point_evidence.append(int(row["Administrative"]))
            data_point_evidence.append(float(row["Administrative_Duration"]))
            data_point_evidence.append(int(row["Informational"]))
            data_point_evidence.append(float(row["Informational_Duration"]))
            data_point_evidence.append(int(row["ProductRelated"]))
            data_point_evidence.append(float(row["ProductRelated_Duration"]))
            data_point_evidence.append(float(row["BounceRates"]))
            data_point_evidence.append(float(row["ExitRates"]))
            data_point_evidence.append(float(row["PageValues"]))
            data_point_evidence.append(float(row["SpecialDay"]))
            mon = row["Month"]
            res = 0
            match mon:
                case "Jan":
                    res = 0
                case "Feb":
                    res = 1
                case "Mar":
                    res = 2
                case "Apr":
                    res = 3
                case "May":
                    res = 4
                case "June":
                    res = 5
                case "Jul":
                    res = 6
                case "Aug":
                    res = 7
                case "Sep":
                    res = 8
                case "Oct":
                    res = 9
                case "Nov":
                    res = 10
                case "Dec":
                    res = 11
                case _:
                    res = -1

            data_point_evidence.append(res)
            data_point_evidence.append(int(row["OperatingSystems"]))
            data_point_evidence.append(int(row["Browser"]))
            data_point_evidence.append(int(row["Region"]))
            data_point_evidence.append(int(row["TrafficType"]))
            vis_type = row["VisitorType"]
            res_vis = 0
            match vis_type:
                case "Returning_Visitor":
                    res_vis = 1
                case "New_Visitor":
                    res_vis = 0
                case _:
                    res_vis = 0
            data_point_evidence.append(res_vis)
            we_type = row["Weekend"]
            res_we = 0
            match we_type:
                case "TRUE":
                    res_we = 1
                case "FALSE":
                    res_we = 0
                case _:
                    res_we = -1
            data_point_evidence.append(res_we)
            label = row["Revenue"]
            res_label = 0
            match label:
                case "TRUE":
                    res_label = 1
                case "FALSE":
                    res_label = 0
                case _:
                    res_label = -1
            evidence.append(data_point_evidence)
            labels.append(res_label)

        data = (evidence, labels)
        return data


def train_model(evidence, labels):
    """
    Given a list of evidence lists and a list of labels, return a
    fitted k-nearest neighbor model (k=1) trained on the data.
    """
    knn = KNeighborsClassifier(n_neighbors=1)
    knn.fit(evidence, labels)
    return knn


def evaluate(labels, predictions):
    """
    Given a list of actual labels and a list of predicted labels,
    return a tuple (sensitivity, specificity).

    Assume each label is either a 1 (positive) or 0 (negative).

    `sensitivity` should be a floating-point value from 0 to 1
    representing the "true positive rate": the proportion of
    actual positive labels that were accurately identified.

    `specificity` should be a floating-point value from 0 to 1
    representing the "true negative rate": the proportion of
    actual negative labels that were accurately identified.
    """
    positive_correct = 0
    negative_correct = 0
    positive = 0
    negative = 0
    for i in range(0, len(labels)):
        if labels[i] == 1:
            positive += 1
            if predictions[i] == 1:
                positive_correct += 1
        elif labels[i] == 0:
            negative += 1
            if predictions[i] == 0:
                negative_correct += 1

    sensitivity = float(positive_correct / positive)
    specificity = float(negative_correct / negative)

    res = (sensitivity, specificity)
    return res



if __name__ == "__main__":
    main()
