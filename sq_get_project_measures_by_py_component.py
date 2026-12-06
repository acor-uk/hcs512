"""
Based upon:
https://sonarcloud.io/api/rules/search?facets=languages%2CimpactSoftwareQualities%2Cstatuses%2Ctags%2Cactive_impactSeverities&organization=acor-uk&ps=1&s=name&activation=true&impactSoftwareQualities=MAINTAINABILITY&languages=py&qprofile=AaEIJhyFTbi2tNkwravd&statuses=READY

"""

import os
import requests
import pandas as pd
import constants as c
import math
import time
import psycopg as pg
from dotenv import load_dotenv


load_dotenv('../.env')
SQ_KEY = os.getenv('SQ_KEY')
PG_USER = os.getenv("PYSCOPG_USER")
PG_PASS = os.getenv("PYSCOPG_PASS")
DB = "hcs_512"

target_metrics = [
    "ncloc",
    "bugs",
    "vulnerabilities",
    "code_smells",
    "classes",
    "cognitive_complexity",
    "complexity",
    "sqale_index",
    "duplicated_blocks",
    "duplicated_lines_density",
    "maintainability_issues",
    "reliability_issues",
    "false_positive_issues"
]

with pg.connect(f"dbname={DB} user={PG_USER} password={PG_PASS}") as conn:

    with conn.cursor() as cur:
        cur.execute(
            f"SELECT sq_project_key FROM projects WHERE status = 'scanned'"
        )

        project_keys = cur.fetchall()


for (project_key,) in project_keys:
    sq_project_key = project_key

    with pg.connect(f"dbname={DB} user={PG_USER} password={PG_PASS}") as conn:

        with conn.cursor() as cur:
            cur.execute(
                f"SELECT component_key FROM projects_components WHERE sq_project_key = '{sq_project_key}'"
            )

            component_keys = cur.fetchall()
        
        print("Rows returned:", len(component_keys))

    #For API Request Authentication

    HEADERS = {
        "Accept": "application/json",
        "Authorization": "Bearer " + SQ_KEY
    }




    component_params= {
        "component": "",
        "metricKeys": "ncloc,bugs,vulnerabilities,code_smells,classes,cognitive_complexity,complexity,sqale_index,duplicated_blocks,duplicated_lines_density,maintainability_issues,reliability_issues,false_positive_issues"
    }

    component_measures_dataframe = pd.DataFrame(columns=[
        "sq_project_key", 
        "component_key",
        "ncloc",
        "bugs",
        "vulnerabilities",
        "code_smells",
        "classes",
        "cognitive_complexity",
        "complexity",
        "sqale_index",
        "duplicated_blocks",
        "duplicated_lines_density",
        "maintainability_issues",
        "reliability_issues",
        "false_positive_issues",
        "id"
    ])



    for (component_key,) in component_keys:

        component_params['component'] = component_key

        try:
            component_response = requests.get(
                c.V1_URL + c.MEASURES_COMPONENT_ENDPOINT,
                headers=HEADERS,
                params=component_params
            )
            component_response.raise_for_status()
            project_key_delimiter = str(component_key).find(":")
            project_key = str(component_key)[0:project_key_delimiter]

            #print(component_response.json())
            component = component_response.json().get("component")
            
            component_id = component.get("id")
            component_measures = component.get("measures",{})
            
            metrics = {}.fromkeys(target_metrics)

            for measure in component_measures:
                metric = measure["metric"]
                value = measure["value"]
                if metric in target_metrics:
                    metrics[metric] = measure.get("value")
            
            print(component_id)
            #print(component_measures)

            component_measures_dataframe.loc[len(component_measures_dataframe)] = {
                "sq_project_key": project_key,
                "component_key": component_key,
                "ncloc": metrics["ncloc"],
                "bugs": metrics["bugs"],
                "vulnerabilities": metrics["vulnerabilities"],
                "code_smells": metrics["code_smells"],
                "classes": metrics["classes"],
                "cognitive_complexity": metrics["cognitive_complexity"],
                "complexity": metrics["complexity"],
                "sqale_index": metrics["sqale_index"],
                "duplicated_blocks": metrics["duplicated_blocks"],
                "duplicated_lines_density": metrics["duplicated_lines_density"],
                "maintainability_issues": metrics["maintainability_issues"],
                "reliability_issues": metrics["reliability_issues"],
                "false_positive_issues": metrics["false_positive_issues"],
                "id":component_id
            }
        
        except requests.RequestException as e:
            print(e)
            continue

        #time.sleep(0.2)

    target_output_filename = f"data/measures/{project_key}_components_measures_pyonly.csv"
    print(target_output_filename)
    file_exists = os.path.isfile(target_output_filename)

    component_measures_dataframe.to_csv(target_output_filename, mode='w', index=False, header=False)

    component_dataframe_sql = "COPY component_measures (sq_project_key,component_key,ncloc,bugs,vulnerabilities,code_smells,classes,cognitive_complexity,complexity,sqale_index,duplicated_blocks,duplicated_lines_density,maintainability_issues,reliability_issues,false_positive_issues,id) FROM STDIN WITH (FORMAT CSV, HEADER)" #using standard input like this is a new one for me

    try:
        with pg.connect(f"dbname={DB} user={PG_USER} password={PG_PASS}") as conn:
            with (
                conn.cursor() as cur,
                open(target_output_filename, "r", encoding="utf-8") as f,
                cur.copy(component_dataframe_sql) as copy   
            ):
                data = f.read()
                print("read", len(data))
                copy.write(data)
                print("written")

            with (conn.cursor() as cur,):

                cur.execute("UPDATE projects SET status = %s where sq_project_key = %s",("sq_measures_collected", sq_project_key))

            print(cur.statusmessage)

            conn.commit()
    except pg.Error as e:
        print(e)