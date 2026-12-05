// Runs on Jenkins start-up: creates the admin user and the pipeline job.
import jenkins.model.Jenkins
import hudson.security.HudsonPrivateSecurityRealm
import hudson.security.FullControlOnceLoggedInAuthorizationStrategy
import hudson.plugins.git.GitSCM
import hudson.plugins.git.BranchSpec
import org.jenkinsci.plugins.workflow.job.WorkflowJob
import org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition

def jenkins = Jenkins.get()

def adminUser = System.getenv('JENKINS_ADMIN_ID') ?: 'admin'
def adminPassword = System.getenv('JENKINS_ADMIN_PASSWORD')

if (adminPassword && !(jenkins.securityRealm instanceof HudsonPrivateSecurityRealm)) {
    def realm = new HudsonPrivateSecurityRealm(false)
    realm.createAccount(adminUser, adminPassword)
    jenkins.securityRealm = realm

    def strategy = new FullControlOnceLoggedInAuthorizationStrategy()
    strategy.allowAnonymousRead = false
    jenkins.authorizationStrategy = strategy
}

def repoUrl = System.getenv('PIPELINE_REPO_URL') ?: 'https://github.com/anshu3006/plant-disease.git'
def jobName = 'plant-disease'

if (jenkins.getItem(jobName) == null) {
    def scm = new GitSCM(repoUrl)
    scm.branches = [new BranchSpec('*/main')]
    def job = jenkins.createProject(WorkflowJob, jobName)
    job.definition = new CpsScmFlowDefinition(scm, 'Jenkinsfile')
    job.description = 'Builds the Plant Disease Detection Docker image and deploys it.'
    job.save()
}

jenkins.numExecutors = 2
jenkins.save()
