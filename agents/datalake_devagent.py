from langchain.tools import tool
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__),'..')))
from utils.llm import llm_picker
from models.agent_schemas import datalakeAgent_Schema
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.graph import StateGraph, START, END
from utils.awsdatalake import AWSDataLake


def _aws_object():
    """
    what is does:
    Initializes and returns an instance of AWSDataLake for AWS S3 interactions.

    returns:
    AWSDataLake: An instance of the AWSDataLake class.
    
    """
    aws_obj =AWSDataLake(
        aws_access_key=os.getenv("AWS_ACCESS_KEY"),
        aws_secret_key=os.getenv("AWS_SECRET_KEY"),
        aws_region=os.getenv("AWS_REGION")
    )

    return aws_obj


#tools

@tool
def upload_file_tool(local_path: str, bucket : str, destination_path: str, overwrite: bool = False) -> str:
    """
    what is does:
    Uploads a file to the specified bucket and destination path.

    parameters:
    local_path (str): The local path of the file to be uploaded.
    bucket (str): The name of the bucket where the file will be uploaded.
    destination_path (str): The destination path in the bucket.
    overwrite (bool): Whether to overwrite the file if it already exists. Default is False.

    returns:
    str: A message indicating the result of the upload operation.
    
    Example:
      upload_file_tool(
        local_path="data/stores.csv",
        bucket="example-data-lake-bucket",
        destination_path="stores.csv",
        overwrite=True
    )
    
    """
    try:
        # Assuming you have an instance of DataLakeStorage named 'datalake_storage'
        aws_obj = _aws_object()
        aws_obj.upload_file(local_path, bucket, destination_path, overwrite)
        return f"File uploaded successfully to {bucket}/{destination_path}"
    except Exception as e:
        return f"An error occurred while uploading the file: {str(e)}"



@tool
def download_file_tool(bucket: str, source_path: str, local_path: str):

    """
    Use this tool to download a file from the data lake to a local path.

    Parameters:
    - bucket (str): The name of the bucket that contains the file.
    - source_path (str): The key (path) of the file inside the bucket.
    - local_path (str): The local destination path, relative to the project root.

    Example:
    download_file_tool(
        bucket="example-data-lake-bucket",
        source_path="stores.csv",
        local_path="data/downloads/stores.csv"
    )
    """
    return _aws_object().download_file(
        bucket=bucket,
        source_path=source_path,
        local_path=local_path
    )

@tool
def copy_file_tool(
    source_bucket: str,
    source_path: str,
    destination_bucket: str,
    destination_path: str,
    overwrite: bool = False
):

    """
    Use this tool to copy a file from one location in the data lake to another. The original file is kept.

    Parameters:
    - source_bucket (str): The bucket that contains the source file.
    - source_path (str): The key (path) of the source file.
    - destination_bucket (str): The bucket where the copy should be created.
    - destination_path (str): The key (path) for the copy.
    - overwrite (bool, optional): Whether to overwrite the destination if it already exists. Defaults to False.

    Example:
    copy_file_tool(
        source_bucket="example-data-lake-bucket",
        source_path="stores.csv",
        destination_bucket="example-data-lake-bucket",
        destination_path="new_directory/stores_copy.csv",
        overwrite=False
    )
    """
    return _aws_object().copy_file(
        source_bucket=source_bucket,
        source_path=source_path,
        destination_bucket=destination_bucket,
        destination_path=destination_path,
        overwrite=overwrite
    )


@tool
def move_file_tool(
    source_bucket: str,
    source_path: str,
    destination_bucket: str,
    destination_path: str,
    overwrite: bool = False
):

    """
    Use this tool to move a file from one location in the data lake to another. The source file is deleted after a successful copy.

    Parameters:
    - source_bucket (str): The bucket that contains the source file.
    - source_path (str): The key (path) of the source file.
    - destination_bucket (str): The bucket where the file should be moved.
    - destination_path (str): The key (path) of the new location.
    - overwrite (bool, optional): Whether to overwrite the destination if it already exists. Defaults to False.

    Example:
    move_file_tool(
        source_bucket="example-data-lake-bucket",
        source_path="new_directory/stores_copy.csv",
        destination_bucket="example-data-lake-bucket",
        destination_path="another_directory/stores.csv",
        overwrite=False
    )
    """
    return _aws_object().move_file(
        source_bucket=source_bucket,
        source_path=source_path,
        destination_bucket=destination_bucket,
        destination_path=destination_path,
        overwrite=overwrite
    )


@tool
def delete_file_tool(bucket: str, path: str):

    """
    Use this tool to permanently delete a file from a bucket in the data lake.

    Parameters:
    - bucket (str): The name of the bucket that contains the file.
    - path (str): The key (path) of the file to delete.

    Example:
    delete_file_tool(
        bucket="example-data-lake-bucket",
        path="another_directory/stores.csv"
    )
    """
    return _aws_object().delete_file(
        bucket=bucket,
        path=path
    )


@tool
def list_files_tool(bucket: str, path: str = "", recursive: bool = True):

    """
    Use this tool to list the files stored under a prefix (folder) in a bucket.

    Parameters:
    - bucket (str): The name of the bucket to list.
    - path (str, optional): The prefix (folder) to list. An empty string lists the whole bucket. Defaults to "".
    - recursive (bool, optional): Whether to include files in nested folders. Defaults to True.

    Example:
    list_files_tool(
        bucket="example-data-lake-bucket",
        path="another_directory/",
        recursive=True
    )
    """
    return _aws_object().list_files(
        bucket=bucket,
        path=path,
        recursive=recursive
    )


@tool
def create_directory_tool(bucket: str, path: str):

    """
    Use this tool to create a directory (folder) in a bucket. A trailing slash is added automatically.

    Parameters:
    - bucket (str): The name of the bucket where the directory should be created.
    - path (str): The path of the directory to create.

    Example:
    create_directory_tool(
        bucket="example-data-lake-bucket",
        path="new_directory/"
    )
    """
    return _aws_object().create_directory(
        bucket=bucket,
        path=path
    )


@tool
def get_file_metadata_tool(bucket: str, path: str):

    """
    Use this tool to get the metadata (size, content type, last modified date, etc.) of a file in a bucket.

    Parameters:
    - bucket (str): The name of the bucket that contains the file.
    - path (str): The key (path) of the file.

    Example:
    get_file_metadata_tool(
        bucket="example-data-lake-bucket",
        path="stores.csv"
    )
    """
    return _aws_object().get_file_metadata(
        bucket=bucket,
        path=path
    )


@tool
def file_exists_tool(bucket: str, path: str):

    """
    Use this tool to check whether a file exists in a bucket.

    Parameters:
    - bucket (str): The name of the bucket to check.
    - path (str): The key (path) of the file to check.

    Example:
    file_exists_tool(
        bucket="example-data-lake-bucket",
        path="stores.csv"
    )
    """
    return _aws_object().file_exists(
        bucket=bucket,
        path=path
    )


@tool
def create_bucket_tool(name: str):

    """
    Use this tool to create a new bucket in the data lake. Bucket names must be globally unique in AWS.

    Parameters:
    - name (str): The name of the bucket to create.

    Example:
    create_bucket_tool(
        name="example-data-lake-bucket"
    )
    """
    return _aws_object().create_bucket(
        name=name
    )


@tool
def list_buckets_tool():

    """
    Use this tool to list all buckets available in the data lake account. Takes no parameters.

    Example:
    list_buckets_tool()
    """
    return _aws_object().list_buckets()


tool_lists = [
    upload_file_tool,
    download_file_tool,
    copy_file_tool,
    move_file_tool,
    delete_file_tool,
    list_files_tool,
    create_directory_tool,
    get_file_metadata_tool,
    file_exists_tool,
    create_bucket_tool,
    list_buckets_tool
]


# llm

llm_instance = llm_picker().agentic_llm()

llm_bind = llm_instance.bind_tools(tool_lists)


# agents nodes and edges

def llm_node(state: datalakeAgent_Schema) -> datalakeAgent_Schema:
    """
    what is does:
    Updates the agent's state based on the provided schema.

    parameters:
    state (datalakeAgent_Schema): The current state of the agent.

    returns:
    datalakeAgent_Schema: The updated state of the agent.
    
    """
    messages = state.messages  # this is pydantic schema object so we use .messages to access the list of messages
    llm_response = llm_bind.invoke(f"""
You're an AWS Data Lake Developer Agent which has access to 
                so many tools to interact with the AWS Data Lake, including uploading, downloading, copying, moving, and deleting files, as well as managing buckets and directories.
                You can take actions using these tools based on the user's requests and the current state of the data lake.
                Also, you might deal with scenarios where multi-step tool callings will be required to fulfill a user's request, and you should plan and execute these steps accordingly.
                For example: A user will request to upload a file to a specific folder,
                you should plan the necessary steps, if you get the error message indicating a missing folder, you should create the folder before retrying the upload.
                Always consider the current state of the data lake and the tools available to you when formulating your actions.
                user messages history :
{str(messages)}
""")

    state.messages = messages + [llm_response]
    return state

def tool_node(state: datalakeAgent_Schema) -> datalakeAgent_Schema:
    """
    what is does:
    Updates the agent's state based on the provided schema.

    parameters:
    state (datalakeAgent_Schema): The current state of the agent.

    returns:
    datalakeAgent_Schema: The updated state of the agent.
    
    """
    messages_input = state.messages

    tool_results = []
    tool_by_name  = {tool.name: tool for tool in tool_lists }

    tool_calls = messages_input[-1].tool_calls

    for tool_call in tool_calls:

        tool = tool_by_name[tool_call["name"]]

        observation =  tool.invoke(tool_call["args"])

        tool_results =  tool_results + [ToolMessage(content=observation, tool_call_id= tool_call["id"])]

        state.messages = messages_input + tool_results
        return state


awsdatalake_agent_graph = StateGraph(datalakeAgent_Schema)
awsdatalake_agent_graph.add_node("llm_node", llm_node)
awsdatalake_agent_graph.add_node("tool_node", tool_node)

awsdatalake_agent_graph.add_edge(START, "llm_node")

def is_tool_call(state: datalakeAgent_Schema) -> str:
    """
    what is does:
    Checks if the last message in the agent's state contains a tool call.

    parameters:
    state (datalakeAgent_Schema): The current state of the agent.

    returns:
    str: "tool_node" if the last message contains a tool call, otherwise "llm_node".
    
    """
    last_message = state.messages[-1]
    if last_message.tool_calls:
        return "tool_node"
    else:
        return "end"

awsdatalake_agent_graph.add_conditional_edges("llm_node", is_tool_call, {"tool_node": "tool_node", "end": END})

awsdatalake_agent_graph.add_edge("tool_node", "llm_node")

awsdatalake_agent = awsdatalake_agent_graph.compile()

if __name__ == "__main__":

    from IPython.display import display, Image
    img = Image(awsdatalake_agent.get_graph().draw_mermaid_png())

    with open("datalake_agent_graph.png", "wb") as f:
        f.write(img.data)

    query = """ 
             I want to upload data to the data lake to the bucket - example-data-lake-bucket . 
                I want to upload a csv file which is located at 'data/products.csv' 
                Please create a folder as well called clouddatalake and upload this file
                into that folder.

    """

    # query = """
    #     I want to download the data from the data lake, specifically from the bucket - example-data-lake-bucket . 
    #     I want to download all the files which are inside clouddatalake folder.
    #     Please save the files inside the local path - "data/downloads"
        
    #     """ 
    
    # query = """
    #         I want to move all the files from my datalake - example-data-lake-bucket  and folder 'clouddatalake' to another location.
    #         Please move them to the same bucket but create a new folder called 'moved_files' and place all the files there.
    #     """

    # query = """
    #         I want to move all the files from my datalake - example-data-lake-bucket  and folder 'clouddatalake' to another location.
    #         Please move them to the same bucket but create a new folder called 'moved_files_new' and place all the files there.
    #     """

    response = awsdatalake_agent.invoke(
        {"messages": [HumanMessage(content=query)]}
    )

    print(response)

    with open("datalake_agent_response.txt", "w", encoding="utf-8") as f:
        f.write(str(response))

    
