"""E7: small neural network (MLP) instead of logistic regression, same features and protocol.

Runs router_e4.py (pre-rerank routers) and cascade_e4b.py (cascades) with every
LogisticRegression replaced by a small MLP:
  MLPClassifier(hidden_layer_sizes=(32, 16), alpha=1e-3, early_stopping=True,
                max_iter=1000, random_state=0)
so the comparison with E4/E4b isolates the model type. Methods named lr_* in the output
are the MLP here. Outputs get the tag suffix _mlp.

Usage
  python3 src/mlp_e7.py results/rerank_per_query_title.csv --tag title
Python 3.6 compatible (scikit-learn 0.24 has MLPClassifier).
"""
import os
import sys

from sklearn.neural_network import MLPClassifier

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import router_e4  # noqa: E402
import cascade_e4b  # noqa: E402


def mlp(C=1.0, max_iter=2000):
    return MLPClassifier(hidden_layer_sizes=(32, 16), alpha=1e-3, early_stopping=True,
                         max_iter=1000, random_state=0)


def main():
    args = sys.argv[1:]
    if "--tag" in args:
        i = args.index("--tag")
        args[i + 1] = args[i + 1] + "_mlp"
    else:
        args += ["--tag", "run_mlp"]
    router_e4.LogisticRegression = mlp
    cascade_e4b.LogisticRegression = mlp
    for mod in (router_e4, cascade_e4b):
        sys.argv = [mod.__file__] + args
        print("\n######## %s with MLP ########" % os.path.basename(mod.__file__))
        mod.main()


if __name__ == "__main__":
    main()
