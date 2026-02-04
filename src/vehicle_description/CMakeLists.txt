cmake_minimum_required(VERSION 3.8)
project(vehicle_description)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# =========================
# Dependencies
# =========================
find_package(ament_cmake REQUIRED)
find_package(xacro REQUIRED)

# =========================
# Install resources
# =========================
# 하나로 통합된 설치 구문입니다.
# 주의: 이 목록에 있는 폴더들(urdf, config, launch)은 
# 실제 왼쪽 파일 탐색기에 물리적으로 존재해야 에러가 나지 않습니다.
install(DIRECTORY
  urdf
  config
  launch
  meshes
  DESTINATION share/${PROJECT_NAME}
)

# =========================
# Testing
# =========================
if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()