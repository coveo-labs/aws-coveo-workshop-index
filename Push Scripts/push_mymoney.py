#!/usr/bin/env python3
from common_push_lib import push_batches_for_source


def main() -> None:
    push_batches_for_source(
        file_glob="mymoney_*.json",
        source_id_env="MYMONEY_SOURCE_ID",
        output_dir="output/mymoney",
        push_api_key_env="MYMONEY_PUSH_API_KEY",
    )


if __name__ == "__main__":
    main()
