from typing import List
from crewai import Agent, Crew, Task
from crewai.project import CrewBase, agent, crew, task
from dotenv import load_dotenv
from models import ChosenJob, JobList, RankedJobList
from tools import web_search_tool
from crewai.knowledge.source.text_file_knowledge_source import TextFileKnowledgeSource


load_dotenv()

text_source = TextFileKnowledgeSource(file_paths=["resume.txt"])


@CrewBase
class JobScrapperCrew:
    agents: List[Agent] = []
    tasks: List[Task] = []

    @agent
    def job_search_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["job_search_agent"],
            tools=[web_search_tool],
        )

    @agent
    def job_matching_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["job_matching_agent"],
            knowledge_sources=[text_source],
        )

    @agent
    def resume_optimization_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["resume_optimization_agent"],
            knowledge_sources=[text_source],
        )

    @agent
    def company_research_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["company_research_agent"],
            tools=[web_search_tool],
            knowledge_sources=[text_source],
        )

    @agent
    def interview_prep_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["interview_prep_agent"],
            knowledge_sources=[text_source],
        )

    # Tasks
    @task
    def job_extraction_task(self) -> Task:
        return Task(
            config=self.tasks_config["job_extraction_task"],
            output_pydantic=JobList,
        )

    @task
    def job_matching_task(self) -> Task:
        return Task(
            config=self.tasks_config["job_matching_task"],
            output_pydantic=RankedJobList,
        )

    @task
    def job_selection_task(self) -> Task:
        return Task(
            config=self.tasks_config["job_selection_task"],
            output_pydantic=ChosenJob,
        )

    @task
    def resume_rewriting_task(self) -> Task:
        return Task(
            config=self.tasks_config["resume_rewriting_task"],
            context=[
                self.job_selection_task(),
            ],
        )

    @task
    def company_research_task(self) -> Task:
        return Task(
            config=self.tasks_config["company_research_task"],
            context=[
                self.job_selection_task(),
            ],
        )

    @task
    def interview_prep_task(self) -> Task:
        return Task(
            config=self.tasks_config["interview_prep_task"],
            context=[
                self.job_selection_task(),
                self.resume_rewriting_task(),
                self.company_research_task(),
            ],
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            verbose=True,
        )


JobScrapperCrew().crew().kickoff(
    inputs={
        "level": "junior",
        "position": "node.js backend developer",
        "location": "Seoul",
    }
)
