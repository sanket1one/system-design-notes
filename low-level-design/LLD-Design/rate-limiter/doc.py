"""
Feature Required:

-> Configurable Limit:
-> Support for Different Time Windows: eg. sliding window, fixed window.
-> Thread Safety:
-> Ease of Configuration
-> Extensibility
-> Metrics and logging



client request ---> check limits ---> config manager -> select strategy => atomic increment ---> Thread safety ---> export stats ----> Metrics and Logging.


Design pattern:

-- strategy Pattern: rate-limiting algo.
-- Singelton Pattern: consistent glabal state.
-- Factory Pattern: Encapsulates the creation loginc for different rate-limiting strategies, promoting clean code and adherence to Open/ close principle.
-- Template Method Pattern: standard process for rate-limiting while allowing specific steps to be defined by subclasses.


Multiple Algorithms:

-> Fixed Window Algorithm: Count the number of request in fixed time windows.
-> Sliding Window Algorithm: Uses a rolling time window to count request.

"""



