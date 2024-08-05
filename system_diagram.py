from diagrams import Diagram, Cluster, Edge
from diagrams.onprem.client import User
from diagrams.aws.migration import ServerMigrationService
from diagrams.onprem.network import Internet
from diagrams.aws.storage import ElasticFileSystemEFS
from diagrams.aws.ml import ApacheMxnetOnAWS
from diagrams.aws.database import Database
from diagrams.aws.ml import DeepLearningAmis

with Diagram("System Architecture", show=False):
    user = User("User")

    with Cluster("User's Computer"):
        browser = Internet("Web Browser")
        folder =  ElasticFileSystemEFS("Archive")

    with Cluster("Backend System"):
        
        str_vector = ApacheMxnetOnAWS("String vectorization")
        faiss = DeepLearningAmis("FAISS")
        with Cluster("Web & Data"):
            web_server = ServerMigrationService("Web Server")
            data_base = Database("Embedings (.npy file)")
        with Cluster("Embedings"):
            embeddings = ApacheMxnetOnAWS("Embedding Creator")
            update = ApacheMxnetOnAWS("Embeding Update")


    folder >> Edge(label = "folder adress") >> browser
    user >> Edge(label="Input local distance") >> browser
    browser >> Edge(label="Send input") >> web_server
    
    web_server >> Edge(label="Location") >> embeddings
    embeddings >> Edge() >> folder
    folder >> Edge() >> embeddings
    embeddings >> Edge(label="save embeddings") >> data_base

    web_server >> Edge(label="Update Request") >> update
    folder >> Edge() >> update
    embeddings >> Edge(label="create embeddings of missing files") >> update
    update >> Edge() >> embeddings
    data_base >> Edge() >> update
    update >> Edge(label="update new embeddings") >> data_base

    web_server >> Edge(label="String request") >> str_vector
    str_vector >> Edge(label="vector") >> faiss
    data_base >> Edge() >> faiss
    faiss >> Edge(label="indexes") >> web_server
    web_server >> Edge(label="Send results") >> browser
    browser >> Edge(label="Display results") >> user
