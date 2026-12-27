# Interview solution

I start from the boundaries that exist: teams, releases and access rights. One or two teams with joint releases fit a monorepo. Independent teams keep their repositories, and I add one spec repository. In both cases components link product requirements by ID, and the pipeline checks the links.
