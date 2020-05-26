import argparse
import os
import time

import yaml


def creator(graph, dataset_id, config_path=None):

    options = safe_load(graph)
    graph_template = options["Graph template"]

    if not os.path.isabs(graph_template):
        graph_template = os.path.join(os.path.dirname(graph), graph_template)

    template = safe_load(graph_template)

    for processor in options[dataset_id]:
        for key in options[dataset_id][processor]:
            if key not in template["processors"][processor]:
                template["processors"][processor].update({key: {}})
            template["processors"][processor][key].update(
                options[dataset_id][processor][key]
            )

    if not config_path:
        config_path = os.path.join("./", os.path.dirname(graph), "metadata")

    localtime = time.localtime(time.time())
    date = "-".join(
        [str(localtime.tm_year), str(localtime.tm_mon), str(localtime.tm_mday)]
    )
    hour = "-".join(
        [str(localtime.tm_hour), str(localtime.tm_min), str(localtime.tm_sec)]
    )
    timestamp = "_".join([date, hour])
    config_path = os.path.join(
        config_path, dataset_id, timestamp, os.path.basename(graph_template)
    )
    os.makedirs(os.path.dirname(config_path), exist_ok=True)
    with open(config_path, "w") as file:
        yaml.safe_dump(template, file)

    return config_path


def safe_load(path):
    if os.path.exists(path):
        with open(path, "r") as file:
            return yaml.safe_load(file)
    raise ValueError(path + " does not exist.")


def main():
    parser = argparse.ArgumentParser(
        description="Graph config file generator",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    parser.add_argument(
        "--options", default=None, help="Location of the options graph file"
    )
    parser.add_argument(
        "--dataset_id",
        default=None,
        help="Options dataset id to select in the yaml file",
    )
    parser.add_argument("--graph_path", default=None, help="Location of the graph file")

    args = parser.parse_args()

    if args.options and args.dataset_id:
        print(creator(args.options, args.dataset_id, config_path=args.graph_path))


if __name__ == "__main__":
    main()
