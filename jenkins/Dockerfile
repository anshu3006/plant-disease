# Jenkins controller with the Docker CLI, used to build and deploy this project.
FROM jenkins/jenkins:lts-jdk17

USER root

# Docker CLI only; builds run on the host's Docker engine through the mounted socket.
COPY --from=docker:27-cli /usr/local/bin/docker /usr/local/bin/docker
COPY --from=docker:27-cli /usr/local/libexec/docker/cli-plugins /usr/local/libexec/docker/cli-plugins
ENV DOCKER_BUILDKIT=1

RUN jenkins-plugin-cli --plugins \
    workflow-aggregator \
    git \
    timestamper \
    pipeline-stage-view

ENV JAVA_OPTS="-Djenkins.install.runSetupWizard=false"

COPY init.groovy.d/ /usr/share/jenkins/ref/init.groovy.d/
