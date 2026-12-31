# Can an RL Agent run a restaurant shift?

*I built a simulated fast food restaurant and trained an agent to manage it. Two runs out of three beat a simple staffing rule. The third only matched it.*

*Pawas Shastri, 30 December 2026*

## Digital Parameterized Model of the Restaurant
The operations in some establishments that we see can be decomposed into a certain number of processes, each of which can be simulated digitally. Take for example a Quick Service Restaurant, where a customer arrives, places an order from a menu, the order goes to kitchen, mains are loaded, order is assembled and handed over to the customer. Each of these processes follow a fixed set of actions which can be parameterised using numbers. Like a process of cooking involves loading/unloading and cooking mains; parameterised by number of cooks, availability of a cook, time taken to load cookers(average), time taken for a batch to cook, time taken to unload(average). In our current setting, these parameters are assumed in a context.csv file. The parameters depend on the nature of restaurant 

Similarly, one can track the metrics such as customers waiting in the queue, inventory of cooked mains, delivery time of each order etc. 
Combining all the processes driven by stochastic arrival of customers (Poisson) gives us a mathematical model of the restaurant. This serves as a digital playground for changing parameters and observing the PnL output facilitating what-if and sensitivity analysis. 

![Process flow of the simulated restaurant, from customer arrival to handoff](images/process-flow.svg)

The simulated restaurant. Orders move down the right side, food down the left, and they meet at assembly.

Customers arrive through five channels: drive-through, dine-in, takeaway, delivery and curbside. If the drive-through lane, kiosk queue or curbside queue is full, the customer is lost. Every five minutes, a forecast decides how much to cook, based on expected orders and those still unfilled. Mains, sides and breads are cooked in batches and thrown away if held too long. An order is assembled once all its cooked items are in stock, then packed, given drinks and handed over. All of these processes run at the same time and share the same workers, so a delay at one station spreads to the others.

## Intelligence Driven by Simulator
Now that we have a simulation, one can deploy intelligent agents that can handle day to day decisions. There are 2 types of agents that are possible here:
#### 1. Reinforcement Learning Agents
This simulator has been packaged as a gym environment which can be directly used to define custom rewards and train any kind of decision policy.

The experiments I did are based on a PPO agent that acts as shift manager. Every 15 minutes it sets the staffing level and how much food to cook ahead, which makes 56 decisions in a 14-hour day.

- **State:** 19 values between 0 and 1, covering time of day, current staffing, customers who arrived and were lost in the last 15 minutes, queue lengths, orders waiting at each stage, cooked stock and unfilled demand. The day's total traffic is hidden from the agent.
- **Actions:** four choices per step. One sets the number of workers (4 to 16, in steps of 2). The other three set the cook-ahead level for mains, sides and breads, from 0 to 2 times the forecast.
- **Reward:** sales handed over, minus food, wages and waste, with penalties for waiting time, lost customers and orders left unfinished at closing. The total is divided by 100.
- **Training:** PPO from Stable-Baselines3 with two hidden layers of 64 units, trained for 200,000 steps (about 3,600 simulated days) on each of three random seeds. Each day has between 600 and 1,600 expected customers.

I compared it with a simple rule that sets staffing from the current arrival rate, using the same 50 unseen days:

| Policy | Average daily reward |
|---|---|
| PPO, seeds 0 and 1 | 65.5 each |
| Simple staffing rule | 62.1 |
| PPO, seed 2 | 61.9 |
| Best fixed setting | 60.5 |
| Random actions | 53.4 |

Two of the three runs beat the rule. They learned to follow demand, with about 4 workers at opening, 9 at lunch, 5 in the afternoon and 8 at dinner. The third kept 6 to 8 workers on in quiet hours, and only matched the rule.

#### 2. LLM Agents
Can a single LLM with not so big a size, be post-trained in this environment under various reward signals. We feed LLM the current state of the restaurant from the simulator (number of pending orders, already cooked mains etc.) and ask it to make any decision? Will we be needing a single agent or multiple agents each trained to make different decisions? This is the scope of future work that I intend to experiment with. 

### Online Learning
Most modern QSR stores digitally ingest their orders as soon as they arrive. These ingested order files may contain items ordered, timestamps..etc. We can directly use these live orders to drive our simulator resulting in a real time digital twin. One can deploy a Deep QL network that learns online in such a setup.
A collection of such RL agents optimised for different decisions can prove to be helpful assistants and provide real time decision recommendations. 

Connecting to live orders can also enable us to calibrate the parameters of the simulation to reflect actual events happening in the store. But how this can be done is a scope of future work. What is the best algorithm that helps us tune the parameters and bridge the sim-to-real gap provided we have access to real time order events.

## Challenges and Future Work
Here is a summary of possible challenges and future work that I suggest : 
#### 1. Simulation Accuracy
How to refine the simulation model to include accurate digital encoding of all the major processes of the restaurant. 
#### 2. Simulation Calibration 
How can one calibrate the parameters of the simulation based on events provided by actual real world store. What kind of data will be required. We can also plug in live video footage to give eyes to the digital simulation, but how to extract calibration signals out of this data? 
#### 3. Large Language Models
How can we train a swarm of LLM agents to make different decisions? These agents need to develop their own world model based on external simulator signals provided.
Do we need multiple agents or a single agent to manage the entire restaurant? 

## Conclusion 
This article presents a base gym environment for a restaurant and a PPO agent trained on it to optimise shift plan. Furthermore, it presents a list of ideas that emerged during its development. The project is intended as an attempt towards a stepping stone to enterprise intelligence using data driven agents.