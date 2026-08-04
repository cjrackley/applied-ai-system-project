# Model Card

## Limitations and Biases

My system was designed to make implementations specific to my project. Constraints are specific to the project and might not give accurate results for any request outside of the projects scope. 

## Potential Misuse and Prevention

Since the agent/claude.md have constraints related to the project, it could be misused. It isn't destructive, it just wont be allowed to do things outside of the constraints. To "prevent" this, take out the project specifc constraints or change them to match a different project. There are constraints like the never modify section that lists certain files related to the project, these would be changed or removed altother.

## Surprises During Reliability Testing

With a detailed enough prompt, the agent was able to implement features with no clarification and only a few loops before all tests passed. The agent was required to run its own code through a linter before finishing a task. It only had one time where the code had any formatting or bugs the linter could find.

## Collaboration with AI: One Helpful and One Flawed Suggestion

When designing the prompt to be given to the agent, claude gave me suggestions on how I could structure my workflow and helped me come up with a good plan. When giving a draft of the prompt to a session with zero context to find some points that could be ambiguous, it pointed to a lot of parts that seemed very clear. It took a few attempts at explaining how the sliders for the preferences work and that they could not be changed the playlist recommendation weight.