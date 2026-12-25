packer {
  required_plugins {
    docker  = { version = "~> 1.0", source = "github.com/hashicorp/docker" }
    ansible = { version = "~> 1", source = "github.com/hashicorp/ansible" }
  }
}

source "docker" "ubuntu" {
  image  = "ubuntu:22.04"
  commit = true
}

build {
  name    = "taskflow-edge"
  sources = ["source.docker.ubuntu"]

  provisioner "shell" {
    inline = ["apt-get update", "apt-get install -y nginx python3 python3-apt", "apt-get clean"]
  }

  # The same Ansible code that configures a running host also bakes the image.
  # The upstream is localhost here because the build container is not on the lab network.
  provisioner "ansible" {
    playbook_file   = "../ansible/site.yml"
    user            = "root"
    use_proxy       = false
    extra_arguments = ["--extra-vars", "ansible_host=${build.ID} ansible_connection=community.docker.docker ansible_user=root ansible_python_interpreter=/usr/bin/python3 upstream_host=127.0.0.1"]
  }

  post-processor "docker-tag" {
    repository = "taskflow-edge"
    tags       = ["1.0.0"]
  }
}
