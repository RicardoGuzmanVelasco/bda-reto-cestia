.PHONY: check challenge draw draw-second ping traffic incident

check:            ## all tests
	pytest

challenge:        ## one challenge: make challenge N=2
	pytest tests/test_challenge$(N).py

draw:             ## the draw of your service: make draw (or make draw USER=your-login)
	python -m company.draw $(if $(filter command line,$(origin USER)),--user $(USER))

draw-second:      ## extra challenge: your second service
	python -m company.draw --second

ping:             ## send one test event and one test error to your service
	python -m company.ping

traffic:          ## one day of customers in the shop
	python -m company.traffic

incident:         ## a bad day: the payments with Bizum fail
	python -m company.traffic --incident --customers 300
