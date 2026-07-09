#pip install langchain openai and snowflake connector
#no patient data otherwise dax will cry

import os
from pathlib import Path
from app_secrets import OPENAI_API_KEY
from sql_execution import execute_sf_query
import streamlit as st
from langchain.prompts import load_prompt
from langchain.llms import OpenAI
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

#create env varible
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY
root_path = [p for p in Path(__file__).parents if p.parts[-1] == "AI_APP_DEMO"][0]


#create front end
st.title("SQL SNOWFLAKE ASSITANT")
user_input = st.text_input("Ask At Your OWN RISK")
tab_titles = ["results","query"]
tabs = st.tabs(tab_titles)

#create input the promtpts
prompt_template = PromptTemplate(
input_varibles = ["input"],
  template = 
    '''Given below is the table structure in the db_rpa database schema in snowflake cloud database
        TBL_RPA (
	      SECTOR VARCHAR(16777216),
	      RUN_TIME_SECONDS NUMBER(38,0),
	      STATUS VARCHAR(16777216),
	      PATIENT_LOCATION VARCHAR(16777216),
	      PRIMARY_PAYOR VARCHAR(16777216),
	      RUN_DATE DATE,
	      PATIENT_ACCOUNT NUMBER(38,0),
	      JOB_NAME VARCHAR(16777216),
	      AMOUNT NUMBER(38,0),
	      DAYS_IN_WORKQUEUE NUMBER(38,0)
        );
    TBL_CONDITION (
	    ID NUMBER(38,0),
	    PATIENT_ACCOUNT NUMBER(38,0),
	    CONDITION VARCHAR(16777216),
	    ADMIT_DATE DATE,
	    DISCHARGE_DATE DATE,
	    LENGTH_OF_STAY NUMBER(38,0)
);
        
            take user questions and response back with sql query.
          example:
          user questions : give me the total patients accounts
          your generated sql query : select count(*) from tbl_rpa
          example :
          user question: give me the average amount by primary payor
          your generated sql query : select primary_payor,avg(amount) 
                                        from tbl_rpa
                                    group by primary_payor 
        example : 
        user question : give me the percentage of job status
        your generated query : select status, count(*) * 100.0 / sum(count(*)) over()
                                from tbl_rpa group by status

        example : 
        user question : give me the lenght of stay by condition
        your generate query : select condition, sum(lenght_of_stay) from tbl_condition group by condition     
                    
        
        example : 
        user question : give me patients with different conditions
        your generated query : select 
                                        b.patient_account
                                        ,b.condition
                                         ,b.admit_date
                                        ,b.discharge_date
                                        ,b.length_of_stay
                                from tbl_rpa a
                                join tbl_condition b on a.patient_account = b.patient_account
                        user question : {input}
        your generated sql query :''')
            

llm = OpenAI(temperature=0.0)

sql_generation_chain = LLMChain(llm=llm, prompt=prompt_template,verbose=True)

if user_input:
    sql_query = sql_generation_chain(user_input)
    results = execute_sf_query(sql_query['text'])

    with tabs[0]:
        st.write(results)
    with tabs[1]:
        st.write(sql_query['text'])


