from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List, Dict
from crewai_tools import SerperDevTool
from dotenv import load_dotenv
from pydantic import BaseModel
load_dotenv()

class TextData(BaseModel):
    type: str
    text: str

class CarouselSlide(BaseModel):
    order: int
    brand_template_id: str
    data: Dict[str, TextData]

class TikTokCarousel(BaseModel):
    data: List[CarouselSlide]
    
@CrewBase
class ArticleMaker():
    """ArticleMaker crew"""

    agents_config = 'config/agents.yaml'
    tasks_config = 'config/tasks.yaml'

    @agent
    def research_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['research_agent'],
            verbose=True,
            tools=[SerperDevTool()]
        )

    @agent
    def content_strategist(self) -> Agent:
        return Agent(
            config=self.agents_config['content_strategist'],
            verbose=True
        )

    @agent
    def content_writer(self) -> Agent:
        return Agent(
            config=self.agents_config['content_writer'],
            verbose=True
        )

    @agent
    def quality_control_agent(self) -> Agent:
        return Agent(
            config=self.agents_config['quality_control_agent'],
            verbose=True,
        )

    # tasks
    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config['research_task'],
            agent=self.research_agent(),
        )
    
    @task
    def content_strategy_task(self) -> Task:
        return Task(
            config=self.tasks_config['content_strategy_task'],
            agent=self.content_strategist(),
        )

    @task
    def content_writing_task(self) -> Task:
        return Task(
            config=self.tasks_config['content_writing_task'],
            agent=self.content_writer(),
            context=[self.research_task(), self.content_strategy_task()],
        )

    @task
    def quality_control_task(self) -> Task:
        return Task(
            config=self.tasks_config['quality_control_task'],
            agent=self.quality_control_agent(),
            context=[self.research_task(), self.content_strategy_task(), self.content_writing_task()],
            output_json=TikTokCarousel,
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=[self.research_agent(), self.content_strategist(), self.content_writer(), self.quality_control_agent()],
            tasks=[self.research_task(), self.content_strategy_task(), self.content_writing_task(), self.quality_control_task()],
            process=Process.sequential,
            verbose=True,
        )