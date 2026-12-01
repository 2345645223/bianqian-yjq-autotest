package com.system.entity;

import lombok.Data;
import java.util.Date;

@Data
public class Admin {
    private Long id;
    private String username;
    private String password;
    private String nickname;
    private Date createTime;
}

