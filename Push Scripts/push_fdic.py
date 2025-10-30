# push_fdic.py
#!/usr/bin/env python3
from common_push_lib import push_batches_for_source
def main(): push_batches_for_source(file_glob="fdic_*.json", source_id_env="FDIC_SOURCE_ID", output_dir="output", push_api_key_env="FDIC_PUSH_API_KEY")
if __name__ == "__main__": main()
