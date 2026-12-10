# standard library imports
import re
from datetime import date, timedelta
import logging

# project imports
from data_generator import config_loader

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)




def validate_organisation(config):
    """Validate the structure and values of the organisations configuration."""
    organisation_ids = set()
    organisation_names = set()

    if ("organisations" in config and isinstance(config["organisations"], list) and config["organisations"]):
        # Loop through organisations
        for organisation in config["organisations"]:         
            # validates that each organisation is a dictionary                      
            if isinstance(organisation, dict):     
                # validates that org_id and name exists and if they do exist....                                 
                if "org_id" in organisation and "name" in organisation:         
                    # check if organisation values are strings and also not empty                    
                    if not isinstance(organisation["org_id"], str) or not organisation["org_id"].strip():                       
                        raise ValueError("org_id must be a non-empty string")
                    if not isinstance(organisation["name"], str) or not organisation["name"].strip():
                        raise ValueError("name must be a non-empty string")
                    else:
                        normalised_name = organisation["name"].strip().lower()
                    if re.fullmatch(r"ORG_\d{3}", organisation["org_id"]) is None:      # validates that org_id value are not empty and is valid
                        raise ValueError("org_id must follow the format ORG_XXX")
                    if organisation["org_id"] in organisation_ids:
                        raise ValueError(f"Duplicate organisation ID: {organisation['org_id']}")
                    else:
                        organisation_ids.add(organisation["org_id"])
                    if normalised_name in organisation_names:
                        raise ValueError(f"Duplicate organisation name: {organisation['name']}")
                    else:
                        organisation_names.add(normalised_name)
                else:
                    raise ValueError("Each organisation must contain 'org_id' and 'name'")                            
            else:
                raise ValueError("Each organisation must be a dictionary")           
                   
        return True
    
    raise ValueError("Your YAML organisations configuration is invalid")



def validate_record_counts(section, section_name):
    """Validate the structure and values of a record-count section."""
    expected_entities = {
        "customers", "categories", "suppliers", "products",
        "discounts", "orders", "order_items", "payments",
        "inventory", "shipments", "returns", "reviews"
        }

    if not isinstance(section, dict) or not section:
        raise ValueError(f"Your YAML generation rules configuration is invalid {section_name}")
    if expected_entities != set(section.keys()):
        raise ValueError(f"Invalid entity names in {section_name}")
    for entity, count in section.items():
        if not isinstance(count, int) or isinstance(count, bool) or count < 0:
            raise ValueError(f"{section_name}: record count for {entity} must be a non-negative integer")
    
    return True
    

def validate_generation_rules(config):
    """Validate the structure and values of the generation rules configuration."""

    if "initial_records" not in config:
        raise ValueError("initial_records doesn't exist in your configuration.")
    if "new_records" not in config:
            raise ValueError("new_records doesn't exist in your configuration.")

    validate_record_counts(config["initial_records"], "initial_records")
    validate_record_counts(config["new_records"], "new_records")

    # Validate initial order status distribution
    status_distribution = config.get("initial_order_status_distribution")

    if not isinstance(status_distribution, dict):
        raise ValueError("Initial order status distribution must be a dictionary.")

    allowed_statuses = {
        "DELIVERED",
        "SHIPPED",
        "PROCESSING",
        "CONFIRMED",
        "PENDING",
        "CANCELLED"
    }

    if set(status_distribution) != allowed_statuses:
        raise ValueError("Invalid order statuses in initial order distribution.")

    for status, count in status_distribution.items():
        if not isinstance(count, int) or isinstance(count, bool) or count < 0:
            raise ValueError(
                f"Invalid count for order status '{status}'."
            )

    if sum(status_distribution.values()) != config["initial_records"]["orders"]:
        raise ValueError(
            "Initial order status distribution must equal initial order count."
        )

    return True


def validate_processing_dates(config):
    """Validate the structure and values of the processing dates configuration."""
    expected_keys = {"start_date", "end_date"}
    initial_keys = {"day", "date", "generation_type"}
    incremental_keys = {"day", "date", "generation_type", "new_records_per_org"}
    expected_scope_keys = {"scope"}

    if "processing_rules" not in config or not isinstance(config["processing_rules"], dict) or not config["processing_rules"]:
        raise ValueError("processing_rules is missing, empty, or not a dictionary.")

    if "new_records_per_org" not in config["processing_rules"] or not isinstance(config["processing_rules"]["new_records_per_org"], dict) \
    or "scope" not in config["processing_rules"]["new_records_per_org"] or config["processing_rules"]["new_records_per_org"]["scope"] != "org_id":
        raise ValueError("new_records_per_org is missing, empty, or not a dictionary with the correct scope.")

    if expected_scope_keys != set(config["processing_rules"]["new_records_per_org"].keys()):
        raise ValueError("Invalid keys in new_records_per_org. Expected key: scope.")
    
    if "processing_dates" not in config["processing_rules"] or not isinstance(config["processing_rules"]["processing_dates"], dict) or not config["processing_rules"]["processing_dates"]:
        raise ValueError("processing_dates is missing, empty, or not a dictionary.")
    
    if expected_keys != set(config["processing_rules"]["processing_dates"].keys()):
        raise ValueError("Invalid keys in processing_dates. Expected keys: start_date, end_date.")
    
    if not isinstance(config["processing_rules"]["processing_dates"]["start_date"], date) or not isinstance(config["processing_rules"]["processing_dates"]["end_date"], date):
        raise ValueError("start_date and end_date must be date objects.")
    
    if config["processing_rules"]["processing_dates"]["start_date"] >= config["processing_rules"]["processing_dates"]["end_date"]:
        raise ValueError("start_date must be earlier than end_date.")
    
    if "processing_days" not in config["processing_rules"] or not isinstance(config["processing_rules"]["processing_days"], list) or not config["processing_rules"]["processing_days"]:
        raise ValueError("processing_days is missing, empty, or not a list.")
    
    if len(config["processing_rules"]["processing_days"]) != 7:
        raise ValueError("processing_days must contain exactly 7 values.")
    
    previous_date = None
    expected_new_records = {
    2: 15,
    3: 17,
    4: 16,
    5: 18,
    6: 17,
    7: 17
    }

    for position, entry in enumerate(config["processing_rules"]["processing_days"], start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"Invalid entry in processing_days: {entry}. Each entry must be a dictionary.")
        generation_type = entry.get("generation_type")

        if generation_type == "initial":
            if set(entry.keys()) != initial_keys:
                raise ValueError("Invalid keys in initial processing day.")
        elif generation_type == "incremental":
            if set(entry.keys()) != incremental_keys:
                raise ValueError("Invalid keys in incremental processing day.") 
        else:
            raise ValueError(f"Invalid generation_type: {generation_type}. Must be 'initial' or 'incremental'.")
        
        if not isinstance(entry["day"], int) or isinstance(entry["day"], bool):
            raise ValueError(f"Invalid day value in entry: {entry}. Day must be an integer.")
        
        if entry["day"] != position:
            raise ValueError(f"Invalid day value in entry: {entry}. Day must match its position in the list.")
        
        if position == 1 and entry["generation_type"] != "initial":
            raise ValueError(f"The first processing day must have generation_type 'initial'. Found: {entry['generation_type']}.")
        elif position > 1 and entry["generation_type"] != "incremental":
            raise ValueError(f"Processing days after the first must have generation_type 'incremental'. Found: {entry['generation_type']}.")
        
        if not isinstance(entry["date"], date):
            raise ValueError(f"Invalid date in processing day: {entry}. Date must be a date object.")
        
        if entry["date"] < config["processing_rules"]["processing_dates"]["start_date"] or entry["date"] > config["processing_rules"]["processing_dates"]["end_date"]:
            raise ValueError(f"Date {entry['date']} in processing day {entry} is outside the range of start_date and end_date.")
        
        if previous_date is not None:
            if entry["date"] != previous_date + timedelta(days=1):
                raise ValueError(f"Processing dates are not consecutive at day {position}.")
        previous_date = entry["date"]

        if position > 1:
            if not isinstance(entry["new_records_per_org"], int) or isinstance(entry["new_records_per_org"], bool) or entry["new_records_per_org"] < 0:
                raise ValueError(f"Invalid new_records_per_org value in entry: {entry}. Must be a non-negative integer.")
            if entry["new_records_per_org"] != expected_new_records[position]:
                raise ValueError(f"Invalid new_records_per_org value in entry: {entry}. Expected {expected_new_records[position]} for day {position}.")
            
    return True



def validate_execution_config(config):
    """Validate the structure and values of the execution configuration."""

    expected_strategy_keys = {
        "skip_successful_processing",
        "retry_failed_processing",
        "retry_scope",
        "retry_incomplete_snapshots",
        "recovery_source",
        "validate_snapshot"
    }

    expected_tracking_keys = {"scope", "statuses"}

    expected_scope = ["org_id", "processing_day"]

    expected_statuses = ["PENDING", "RUNNING", "COMPLETED", "FAILED"]

    expected_metadata_fields = {
        "started_at",
        "completed_at",
        "failed_at",
        "retry_count",
        "error_message",
        "total_retry_count"
    }
    
    if "execution_strategy" not in config or not isinstance(config["execution_strategy"], dict) or not config["execution_strategy"]:
        raise ValueError("execution_strategy is missing, empty, or not a dictionary.")

    if expected_strategy_keys != set(config["execution_strategy"].keys()):
        raise ValueError("Invalid expected keys in execution_strategy.")

    for entry, value in config["execution_strategy"].items():
        if entry in {"skip_successful_processing", "retry_failed_processing", "retry_incomplete_snapshots", "validate_snapshot"}:
            if not isinstance(value, bool):
                raise ValueError(f"Invalid value for {entry} in execution_strategy. Must be a boolean.")
        if entry in {'retry_scope', 'recovery_source'}:
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Invalid value for {entry} in execution_strategy. Must be a non-empty string.")
            if entry == 'retry_scope':
                if value != "failed_orgs_only":
                    raise ValueError(f"Invalid value for retry_scope in execution_strategy. Must be 'failed_orgs_only'.")
            elif entry == 'recovery_source':
                if value != "last_successful_snapshot":
                    raise ValueError(f"Invalid value for recovery_source in execution_strategy. Must be 'last_successful_snapshot'.")

    """Validating execution metadata configuration."""

    if "execution_tracking" not in config or not isinstance(config["execution_tracking"], dict) or not config["execution_tracking"]:
        raise ValueError("execution_tracking is missing, empty, or not a dictionary.")

    if expected_tracking_keys != set(config["execution_tracking"].keys()):
        raise ValueError("Invalid expected keys in execution_tracking.")

    if "scope" not in config["execution_tracking"] or not isinstance(config["execution_tracking"]["scope"], list) \
        or not config["execution_tracking"]["scope"]:
        raise ValueError("scope is missing, empty, or not a list in execution_tracking.")

    if "statuses" not in config["execution_tracking"] or not isinstance(config["execution_tracking"]["statuses"], list) \
        or not config["execution_tracking"]["statuses"]:
        raise ValueError("statuses is missing, empty, or not a list in execution_tracking.")

    if set(config["execution_tracking"]["scope"]) != set(expected_scope):
        raise ValueError("Invalid scope values. Expected: org_id and processing_day.")

    if set(config["execution_tracking"]["statuses"]) != set(expected_statuses):
        raise ValueError("Invalid statuses values. Expected: PENDING, RUNNING, COMPLETED, FAILED.")

    """Validating execution tracking configuration."""
    if "execution_metadata" not in config or not isinstance(config["execution_metadata"], dict) or not config["execution_metadata"]:
        raise ValueError("execution_metadata is missing, empty, or not a dictionary.")
    
    if "fields" not in config["execution_metadata"] or not isinstance(config["execution_metadata"]["fields"], list) or not config["execution_metadata"]["fields"]:
        raise ValueError("fields is missing, empty, or not a list in execution_metadata.")

    if expected_metadata_fields != set(config["execution_metadata"]["fields"]):
        raise ValueError("Invalid expected fields in execution_metadata.")

    if len(config["execution_tracking"]["scope"]) != len(expected_scope) or set(config["execution_tracking"]["scope"]) != set(expected_scope):
        raise ValueError("Invalid scope values. Expected: org_id and processing_day.")

    return True


def load_and_validate_configs():
    """Load and validate all the four configuration files."""

    config_files = {
        "organisations": "config/organisations.yaml",
        "generation_rules": "config/generation_rules.yaml",
        "pipeline_schedule": "config/processing_dates.yaml",
        "execution_config": "config/execution_config.yaml"
    }

    configs = {}

    for key, file_path in config_files.items():
        configs[key] = config_loader.load_config(file_path)

    # Validate all configurations
    # Your four validation calls go here

    validate_organisation(configs["organisations"])
    logging.info("Organisation configuration validated successfully.")
    validate_generation_rules(configs["generation_rules"])
    logging.info("Generation rules configuration validated successfully.")
    validate_processing_dates(configs["pipeline_schedule"])
    logging.info("Pipeline schedule configuration validated successfully.")
    validate_execution_config(configs["execution_config"])
    logging.info("Execution configuration validated successfully.")

    return configs


if __name__ == "__main__":
    configs = load_and_validate_configs()
    logging.info("All configuration files loaded and validated successfully.")
